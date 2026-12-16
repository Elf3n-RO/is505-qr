import initSqlJs from 'sql.js/dist/sql-wasm-inline.js'
import {schema, validate} from './domain.mjs'
import {readFile, mkdir, writeFile, rename} from 'node:fs/promises'
import {join} from 'node:path'
import {randomUUID} from 'node:crypto'

const engine = initSqlJs()
const locks = new Map()
const conflict = () => Object.assign(new Error('Hay cambios más recientes. Actualiza la página.'), {status: 409})
const invalid = msg => Object.assign(new Error(msg), {status: 422})
const root = process.env.DATA_DIR || '.data'

async function readBytes(key) {
  if (process.env.BLOB_READ_WRITE_TOKEN) {
    const {get} = await import('@vercel/blob')
    const doc = await get(key, {access: 'private', useCache: false})
    if (!doc) return {}
    return {bytes: new Uint8Array(await new Response(doc.stream).arrayBuffer()), etag: doc.blob.etag}
  }
  if (process.env.VERCEL) throw new Error('Almacén privado pendiente')
  try { return {bytes: await readFile(join(root, key))} }
  catch (err) { if (err.code === 'ENOENT') return {}; throw err }
}

async function commit(key, data, etag) {
  if (process.env.BLOB_READ_WRITE_TOKEN) {
    const {put} = await import('@vercel/blob')
    try {
      await put(key, Buffer.from(data), {access:'private', addRandomSuffix:false,
        contentType:'application/vnd.sqlite3', ...(etag ? {allowOverwrite:true, ifMatch:etag} : {})})
    } catch (e) {
      if (/Precondition|already exists/i.test(e.name+' '+e.message)) throw conflict()
      throw e
    }
    return
  }
  await mkdir(root, {recursive: true})
  const tmp = join(root, randomUUID()+'.tmp')
  await writeFile(tmp, data)
  await rename(tmp, join(root, key))
}

function clean(input) {
  if (!input || typeof input !== 'object') throw invalid('Faltan datos.')
  const result = {}
  for (const [name, fields] of Object.entries(schema)) {
    if (!Array.isArray(input[name]) || input[name].length > 1000) throw invalid('Revisa el número de registros.')
    const ids = new Set()
    result[name] = input[name].map(obj => {
      const row = {}
      for (const [field, kind] of Object.entries(fields)) {
        const x = obj?.[field]
        const good = kind === 'string' ? typeof x === 'string' && x.length <= 512
          : kind === 'number' ? Number.isFinite(x) && x >= 0 && x <= 1000000 : typeof x === 'boolean'
        if (!good) throw invalid('Hay un valor inválido en '+field+'.')
        row[field]=x
      }
      if (!row.id.trim() || ids.has(row.id)) throw invalid('Identificador vacío o repetido.')
      ids.add(row.id)
      return row
    })
  }
  const message = validate(result)
  if (message) throw invalid(message)
  return result
}

function readRows(db, table) {
  const r = db.exec('SELECT * FROM "' + table + '" ORDER BY rowid')[0]
  return r ? r.values.map(values => Object.fromEntries(r.columns.map((field,i) =>
    [field, schema[table][field] === 'boolean' ? Boolean(values[i]) : values[i]]))) : []
}

async function transaction(key, change) {
  const SQL=await engine
  const {bytes,etag}=await readBytes(key)
  const db = new SQL.Database(bytes)
  try {
    db.run('CREATE TABLE IF NOT EXISTS metadata (rev INTEGER NOT NULL)')
    const rev = db.exec('SELECT rev FROM metadata')[0]?.values[0][0] ?? 0
    if (change === undefined) {
      return {revision:rev, data:rev ? Object.fromEntries(Object.keys(schema).map(t=>[t,readRows(db,t)])) : null}
    }
    if (change?.revision !== rev) throw conflict()
    const data=clean(change.data)
    db.run('BEGIN')
    for(const [table, fields] of Object.entries(schema)) {
      const names=Object.keys(fields)
      const cols=names.map(name=>'"'+name+'" '+(fields[name]==='string'?'TEXT':fields[name]==='boolean'?'INTEGER':'REAL')+' NOT NULL'+(name==='id'?' PRIMARY KEY':''))
      db.run('CREATE TABLE IF NOT EXISTS "'+table+'" ('+cols.join(',')+')')
      db.run('DELETE FROM "'+table+'"')
      const stmt=db.prepare('INSERT INTO "'+table+'" VALUES ('+names.map(()=>'?').join(',')+')')
      try { for(const row of data[table]) stmt.run(names.map(k=>fields[k]==='boolean'?Number(row[k]):row[k])) }
      finally { stmt.free() }
    }
    db.run('DELETE FROM metadata')
    db.run('INSERT INTO metadata VALUES (?)',[rev+1])
    db.run('COMMIT')
    await commit(key,db.export(),etag)
    return {revision:rev+1, data}
  } finally { db.close() }
}

export function workspace(id, change) {
  if (!/^[a-f0-9]{64}$/.test(id)) throw invalid('Sesión inválida.')
  const key=id+'.sqlite'
  const prev=locks.get(key) ?? Promise.resolve()
  const next=prev.catch(()=>{}).then(()=>transaction(key,change))
  locks.set(key,next)
  return next.finally(()=>{ if (locks.get(key)===next) locks.delete(key) })
}

