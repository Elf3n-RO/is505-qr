import {copyFileSync, mkdirSync, existsSync} from 'node:fs'
mkdirSync('dist', {recursive: true})
for (const filename of ['index.html', 'LICENSE', 'THIRD_PARTY_NOTICES.md']) {
  if (existsSync(filename)) copyFileSync(filename, 'dist/' + filename)
}
