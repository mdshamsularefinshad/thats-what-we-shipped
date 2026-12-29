import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Run } from '../types'

const TEAM: Record<string, { name: string; role: string }> = {
  'erin-explorer': { name: 'Erin', role: 'explorer' },
  'oscar-researcher': { name: 'Oscar', role: 'researcher' },
  'jim-architect': { name: 'Jim', role: 'architect' },
  'pam-designer': { name: 'Pam', role: 'designer' },
  'darryl-implementer': { name: 'Darryl', role: 'implementer' },
  'creed-tester': { name: 'Creed', role: 'tester' },
  'dwight-reviewer': { name: 'Dwight', role: 'reviewer' },
}

const LABEL = {
  working: { mark: '●', text: 'Working', color: 'warning' },
  done: { mark: '✓', text: 'Done', color: 'success' },
  failed: { mark: '✕', text: 'Failed', color: 'error' },
  stopped: { mark: '■', text: 'Stopped', color: 'inactive' },
} as const

const runs = atom({ plugin: 'factory-faces', key: 'runs' } as const, {}, {
  shape: 'runs-1',
})

const clip = (text: string, max: number) =>
  text.length > max ? `${text.slice(0, max - 1).trimEnd()}…` : text

// A report may open with a line in the agent's own voice: `> …`.
const OPENING_QUOTE = /^\s*>[ \t]*(\S.*)/

export const quoteOf = (report: string): string | undefined => {
  const quote = OPENING_QUOTE.exec(report)?.[1]

  return quote === undefined ? undefined : clip(quote.replace(/\*\*|`/g, '').trim(), 160)
}

// The first two lines of a report that say something: no opening quote, headings, tables or fences.
export const findingsOf = (report: string): string[] =>
  report
    .replace(OPENING_QUOTE, '')
    .split('\n')
    .map(line => line.trim())
    .filter(line => line !== '' && !/^(#|\||```|-{3,}$)/.test(line))
    .map(line => line.replace(/^([-*]|\d+\.)\s+/, '').replace(/\*\*|`/g, ''))
    .slice(0, 2)
    .map(line => clip(line, 160))

const pictures = new Map<string, string>()

// Each face is read from the mod's own folder once.
const pictureOf = async ($: EngineInterface, face: string): Promise<string> => {
  const known = pictures.get(face)

  if (known !== undefined) {
    return known
  }

  const { base64: png } = await $.fs.read(`${$.plugin.root}/faces/${face}.png`, { as: 'bytes' })
  pictures.set(face, png)

  return png
}

type Drawing = Parameters<EngineInterface['ui']['resolve']>[0]

const cardOf = async ($: EngineInterface, e: Drawing, run: Run) => {
  const member = TEAM[run.member]!
  const { Box, Image, Text } = $.ui.resolve(e)
  const hasPictures = e.surface === 'desktop' || e.surface === 'terminal'
  const png = hasPictures
    ? await pictureOf($, member.name.toLowerCase())
    : ''
  const label = LABEL[run.status]
  const lines = run.findings.length > 0 ? run.findings : [run.task]

  return (
    <Box borderStyle="round" borderColor="promptBorder" paddingX={2.25} paddingY={1} columnGap={2.25} alignItems="center">
      {png !== '' && <Image source={{ png }} columns={5} rows={3} alt=" " />}
      <Box flexDirection="column" flexGrow={1} flexShrink={1} rowGap={0.25}>
        <Box gap="sm" alignItems="center">
          <Text weight="semibold">{member.name}</Text>
          <Text size="footnote" dimColor>{member.role}</Text>
          <Text size="footnote" dimColor>
            <Text color={label.color}>{label.mark}</Text> {label.text}
          </Text>
        </Box>
        {run.quote !== undefined && <Text size="footnote" wrap="wrap">“{run.quote}”</Text>}
        {lines.map(line => <Text size="footnote" dimColor wrap="truncate-end">{line}</Text>)}
      </Box>
    </Box>
  )
}

export const register: Register = on => {
  on('agent.spawn', async ($, e, next) => {
    const id = e.tool_use_id

    if (!(e.subagentType in TEAM) || id === '') {
      return next(e)
    }

    const run: Run = {
      agentId: e.resume?.agentId ?? '',
      member: e.subagentType,
      task: clip(e.description, 120),
      status: 'working',
      findings: [],
    }
    await update($, runs, all => ({ ...all, [id]: run }))
    const started = await next(e)
    const isRefused = started.deny !== undefined
    await update($, runs, all => {
      const now = all[id] ?? run

      return {
        ...all,
        [id]: isRefused
          ? { ...now, status: 'failed' as const }
          : { ...now, agentId: started.agentId ?? now.agentId },
      }
    })

    return started
  })

  on('agent.report', async ($, e, next) => {
    if (e.subagentType in TEAM) {
      const status: Run['status'] = e.status === 'completed' ? 'done' : e.status
      const findings = findingsOf(e.text)
      const quote = quoteOf(e.text)
      await update($, runs, all => {
        const id = Object.keys(all)
          .reverse()
          .find(key => all[key]?.agentId === e.agentId)
        const run = id === undefined ? undefined : all[id]

        return id === undefined || run === undefined
          ? all
          : { ...all, [id]: { ...run, status, findings, quote } }
      })
    }

    return next(e)
  })

  on('ui.render', { component: 'AssistantMessage' }, async ($, e, next) => {
    if (!e.props.isFirstOfReply || e.props.text.trim() === '') {
      return next(e)
    }

    const { Box, Image, Text } = $.ui.resolve(e)
    const hasPictures = e.surface === 'desktop' || e.surface === 'terminal'
    const png = hasPictures ? await pictureOf($, 'michael') : ''

    return (
      <Box flexDirection="column" gap="xs">
        <Box gap="sm" alignItems="center">
          {png !== '' && <Image source={{ png }} columns={5} rows={2} alt=" " />}
          <Text weight="semibold">Michael</Text>
        </Box>
        {await next(e)}
      </Box>
    )
  })

  on('ui.render', { component: 'ToolUse' }, async ($, e, next) => {
    const run = (await read($, runs))[e.props.tool_use_id]

    if (run === undefined || TEAM[run.member] === undefined) {
      return next(e)
    }

    const { Box } = $.ui.resolve(e)

    return (
      <Box flexDirection="column" gap="xs">
        {await cardOf($, e, run)}
        {await next(e)}
      </Box>
    )
  })

  // Calls made together fold into one line; an expanded group draws each as a ToolUse, handled above.
  on('ui.render', { component: 'ToolGroup' }, async ($, e, next) => {
    if (e.props.isExpanded) {
      return next(e)
    }

    const all = await read($, runs)
    const team = e.props.calls.flatMap(call => {
      const run = all[call.tool_use_id ?? '']

      return run === undefined || TEAM[run.member] === undefined ? [] : [run]
    })

    if (team.length === 0) {
      return next(e)
    }

    const { Box } = $.ui.resolve(e)

    return (
      <Box flexDirection="column" gap="xs">
        {await Promise.all(team.map(run => cardOf($, e, run)))}
        {await next(e)}
      </Box>
    )
  })
}
