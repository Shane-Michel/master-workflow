import { spawnSync } from 'node:child_process'

const python = process.platform === 'win32' ? 'python' : 'python3'
const args = process.argv[2] === 'smoke'
  ? ['scripts/smoke.py', process.execPath, process.env.npm_execpath]
  : ['scripts/kit.py', 'npm']
const result = spawnSync(python, args, { stdio: 'inherit' })
if (result.error) throw result.error
process.exitCode = result.status ?? 1
