#!/usr/bin/env node
import path from 'node:path'
import { createInterface } from 'node:readline/promises'
import { analyze, plan, version } from './project.mjs'
import { inspect, apply, nested, receipt } from './storage.mjs'

const help = `master-workflow <command> [directory] [--dry-run] [--yes]
  init     install in the selected project (default: current directory)
  update   upgrade a recognized installation to the bundled version
  status   show versions and effective root instructions without writing
  doctor   diagnose root conflicts, private state and nested scopes (read only)
  remove   remove verified CLI-owned content only
  --dry-run  preview a mutation without writing
  --yes      approve a mutation (required without a terminal)
  --help, --version
Exit: 0 success or preview, 1 unsafe, incomplete diagnosis or failure,
      2 usage error or declined write.`

function usage(message) {
  console.error(message)
  process.exitCode = 2
}

async function run(args) {
  if (args.includes('--help') || !args.length) return console.log(help)
  if (args.length === 1 && args[0] === '--version') return console.log(version)
  const [command, ...options] = args
  const readonly = ['status', 'doctor'].includes(command)
  const targets = options.filter(arg => !arg.startsWith('-'))
  const flags = options.filter(arg => arg.startsWith('-'))
  if ((!readonly && !['init', 'update', 'remove'].includes(command)) ||
      flags.some(flag => readonly || !['--dry-run', '--yes'].includes(flag)) ||
      targets.length > 1 || targets[0] === '')
    return usage('Invalid command, target or flag. See --help.')
  const root = path.resolve(targets[0] ?? '.')
  console.log('Target', JSON.stringify(root), '| bundled', version)
  const before = inspect(root)
  const info = analyze(before)
  console.log('Installed', info.installed, '| active root', info.active, '|', info.state)
  if (info.state === 'missing' && command === 'init')
    console.log('First install. Missing workflow files are expected. Review the proposed changes below.')
  else for (const issue of info.issues) console.log(issue)
  if (command === 'status') return
  if (command === 'doctor') {
    console.log('Root checks only. Review nested instructions, client limits and activation in a fresh session.')
    console.log('Nested instruction files:', nested(root), '(excludes links, dependencies, Git and private records)')
    if (before[receipt] === null) console.log('No CLI record. Existing files require manual removal.')
    if (info.state !== 'current') {
      if (['missing', 'partial', 'outdated'].includes(info.state)) {
        const action = info.state === 'outdated' ? 'update' : 'init'
        console.log('Preview on the same target with', action, '--dry-run.')
      } else console.log('Resolve the reported issues manually, then run doctor again.')
      process.exitCode = 1
    }
    return
  }

  const changes = plan(command, before, info)
  if (!Object.keys(changes).length) return console.log('Already current.')
  for (const [name, next] of Object.entries(changes))
    console.log(next === null ? 'Remove' : before[name] === null ? 'Create' : 'Update', name)
  console.log('Back up changes privately under .master-workflow-*/.')
  if (flags.includes('--dry-run')) return console.log('Preview only.')
  if (!flags.includes('--yes')) {
    if (!process.stdin.isTTY || !process.stdout.isTTY) return usage('Noninteractive writes require --yes.')
    const prompt = createInterface({ input: process.stdin, output: process.stdout })
    try {
      if (!/^y(es)?$/i.test((await prompt.question('Apply these changes? [y/N] ')).trim()))
        return usage('Cancelled.')
    } finally { prompt.close() }
  }
  apply(root, before, changes)
  console.log('Verified changes. Start a fresh Codex session.')
}

run(process.argv.slice(2)).catch(error => {
  console.error('Error:', error.code ?? error.message)
  process.exitCode = 1
})
