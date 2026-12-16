import {test} from 'node:test'
import assert from 'node:assert/strict'
import {mkdtemp, readdir, readFile, rm} from 'node:fs/promises'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {createServer} from 'node:http'
import {example,invalidExample} from './server/domain.mjs'

test('API y SQLite conservan los datos, aíslan usuarios y rechazan conflictos', async t => {
  const dir=await mkdtemp(join(tmpdir(),'devops-test-'))
  process.env.DATA_DIR=dir
  delete process.env.BLOB_READ_WRITE_TOKEN
  delete process.env.VERCEL
  const {default:handler}=await import('./api/workspace.js')
  const server=createServer(handler)
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve))
  t.after(async()=>{server.close();await rm(dir,{recursive:true,force:true})})
  const url='http://127.0.0.1:'+server.address().port+'/api/workspace'
  const initial=await fetch(url)
  assert.deepEqual(await initial.json(),{revision:0,data:null})
  const cookie=initial.headers.get('set-cookie').split(';')[0]
  const send=(revision,data)=>fetch(url,{method:'PUT',headers:{cookie,'content-type':'application/json'},body:JSON.stringify({revision,data})})
  assert.equal((await send(0,invalidExample)).status,422)
  assert.equal((await send(0,example)).status,200)
  assert.equal((await send(0,example)).status,409)
  const read=()=>fetch(url,{headers:{cookie}}).then(r=>r.json())
  assert.deepEqual(await read(),{revision:1,data:example})
  assert.deepEqual(await (await fetch(url)).json(),{revision:0,data:null})
  const files=await readdir(dir)
  assert.equal(files.length,1)
  assert.equal((await readFile(join(dir,files[0]))).subarray(0,15).toString(),'SQLite format 3')
  const empty=Object.fromEntries(Object.keys(example).map(k=>[k,[]]))
  assert.equal((await send(1,empty)).status,200)
  assert.deepEqual(await read(),{revision:2,data:empty})
})
