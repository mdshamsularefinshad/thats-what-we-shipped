import { expect, test } from 'claude-code/testing'

const row = (id: string, surface: 'desktop' | 'vscode' = 'desktop') =>
  ({
    plugin: 'factory-faces',
    surface,
    component: 'ToolUse',
    requestId: id,
    props: { tool_use_id: id, tool: 'Agent', input: {}, isRunning: false, isErrored: false, isInterrupted: false },
  }) as const

const engine = (on: any) => {
  on('fs.read', () => ({ value: { base64: 'iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAYAAABytg0kAAAAFElEQVR4nGP8z8Dwn4GBgYGJAQoAHxcCAk+Uzr4AAAAASUVORK5CYII=' } }))
  on('ui.render', ($: any, e: any) => {
    const { Text } = $.ui.resolve(e)

    return <Text>engine row</Text>
  })
}

const spawn = (id: string, subagentType: string) =>
  ({ tool_use_id: id, subagentType, description: 'Map the reports page', prompt: 'x' }) as any

test('a factory agent gets a card that goes from working to done', async ($, on) => {
  engine(on)
  on('agent.spawn', () => ({ model: 'haiku', agentId: 'a1' }))
  on('agent.report', (_, e) => ({ text: e.text }))

  await $.agent.spawn(spawn('t1', 'erin-explorer'))
  const ui = await $.ui.mount(row('t1'))
  expect((await ui.find({ type: 'Text', text: /Working/ }))?.text).toBe('● Working')
  expect((await ui.find({ type: 'Text', text: /Map the reports/ }))?.text).toBe('Map the reports page')
  expect(await ui.find({ type: 'Image' })).toBeDefined()
  expect((await ui.find({ type: 'Text', text: /engine row/ }))?.text).toBe('engine row')

  const passed = await $.agent.report({
    agentId: 'a1', subagentType: 'erin-explorer', status: 'completed',
    text: '## Files\n- **lib/csv.ts** has a `CSV` helper\n\n| a | b |\n2. Second line\nThird line',
  } as any)
  expect((passed as any).text).toContain('## Files')
  await ui.unmount()

  const after = await $.ui.mount(row('t1'))
  expect((await after.find({ type: 'Text', text: /Done/ }))?.text).toBe('✓ Done')
  expect((await after.find({ type: 'Text', text: /csv/ }))?.text).toBe('lib/csv.ts has a CSV helper')
  expect((await after.find({ type: 'Text', text: /Second/ }))?.text).toBe('Second line')
  expect(await after.find({ type: 'Text', text: /Third/ })).toBeUndefined()
  await after.unmount()
})

test('an opening quote is shown as speech, above the findings', async ($, on) => {
  engine(on)
  on('agent.spawn', () => ({ model: 'sonnet', agentId: 'a11' }))
  on('agent.report', (_, e) => ({ text: e.text }))
  await $.agent.spawn(spawn('t11', 'darryl-implementer'))
  await $.agent.report({
    agentId: 'a11', subagentType: 'darryl-implementer', status: 'completed',
    text: '> Mike. No.\n\n## Tasks\n- [1] done\n- [2] done\n> a later quote',
  } as any)

  const ui = await $.ui.mount(row('t11'))
  expect((await ui.find({ type: 'Text', text: /Mike/ }))?.text).toBe('“Mike. No.”')
  expect((await ui.find({ type: 'Text', text: /\[1\]/ }))?.text).toBe('[1] done')
  expect((await ui.find({ type: 'Text', text: /\[2\]/ }))?.text).toBe('[2] done')
  await ui.unmount()

  // The same agent continued, now without a quote: the old one goes.
  await $.agent.report({ agentId: 'a11', subagentType: 'darryl-implementer', status: 'completed', text: '## Tasks\n- [3] blocked' } as any)
  const after = await $.ui.mount(row('t11'))
  expect(await after.find({ type: 'Text', text: /“/ })).toBeUndefined()
  expect((await after.find({ type: 'Text', text: /\[3\]/ }))?.text).toBe('[3] blocked')
  await after.unmount()
})

test('a refused start shows as failed', async ($, on) => {
  engine(on)
  on('agent.spawn', () => ({ deny: 'no' }))
  await $.agent.spawn(spawn('t2', 'jim-architect'))
  const ui = await $.ui.mount(row('t2'))
  expect((await ui.find({ type: 'Text', text: /Failed/ }))?.text).toBe('✕ Failed')
  await ui.unmount()
})

test('other agents and other tools keep the normal row', async ($, on) => {
  engine(on)
  on('agent.spawn', () => ({ model: 'haiku', agentId: 'a3' }))
  await $.agent.spawn(spawn('t3', 'Explore'))
  const ui = await $.ui.mount(row('t3'))
  expect(await ui.find({ type: 'Image' })).toBeUndefined()
  expect((await ui.find({ type: 'Text' }))?.text).toBe('engine row')
  await ui.unmount()
})

test('Michael heads a reply once, and VS Code gets the name alone', async ($, on) => {
  engine(on)
  const reply = (surface: 'desktop' | 'vscode', isFirstOfReply: boolean) =>
    ({ plugin: 'factory-faces', surface, component: 'AssistantMessage', requestId: `m-${surface}-${isFirstOfReply}`, props: { text: 'Hello', isFirstOfReply } }) as const

  const first = await $.ui.mount(reply('desktop', true))
  expect((await first.find({ type: 'Text', text: /Michael/ }))?.text).toBe('Michael')
  expect(await first.find({ type: 'Image' })).toBeDefined()
  await first.unmount()

  const later = await $.ui.mount(reply('desktop', false))
  expect(await later.find({ type: 'Text', text: /Michael/ })).toBeUndefined()
  await later.unmount()

  const code = await $.ui.mount(reply('vscode', true))
  expect((await code.find({ type: 'Text', text: /Michael/ }))?.text).toBe('Michael')
  expect(await code.find({ type: 'Image' })).toBeUndefined()
  await code.unmount()
})

const call = (tool: string, tool_use_id?: string) =>
  ({ tool, tool_use_id, input: {}, isRunning: false, isErrored: false, isInterrupted: false })

const group = (id: string, calls: ReturnType<typeof call>[], isExpanded = false) =>
  ({
    plugin: 'factory-faces',
    surface: 'desktop',
    component: 'ToolGroup',
    requestId: id,
    props: { calls, isActive: false, isExpanded },
  }) as const

test('an agent folded into a group keeps its card, from working to done', async ($, on) => {
  engine(on)
  on('agent.spawn', () => ({ model: 'sonnet', agentId: 'a5' }))
  on('agent.report', (_, e) => ({ text: e.text }))
  await $.agent.spawn(spawn('t5', 'pam-designer'))

  const ui = await $.ui.mount(group('g1', [call('Bash', 'b1'), call('Agent', 't5')]))
  expect((await ui.find({ type: 'Text', text: /Pam/ }))?.text).toBe('Pam')
  expect((await ui.find({ type: 'Text', text: /Working/ }))?.text).toBe('● Working')
  expect(await ui.find({ type: 'Image' })).toBeDefined()
  expect((await ui.find({ type: 'Text', text: /engine row/ }))?.text).toBe('engine row')
  await ui.unmount()

  await $.agent.report({ agentId: 'a5', subagentType: 'pam-designer', status: 'completed', text: 'Two screens' } as any)
  const after = await $.ui.mount(group('g1', [call('Bash', 'b1'), call('Agent', 't5')]))
  expect((await after.find({ type: 'Text', text: /Done/ }))?.text).toBe('✓ Done')
  expect((await after.find({ type: 'Text', text: /Two screens/ }))?.text).toBe('Two screens')
  await after.unmount()
})

test('a group with two factory agents shows both cards', async ($, on) => {
  engine(on)
  on('agent.spawn', () => ({ model: 'sonnet', agentId: 'a6' }))
  await $.agent.spawn(spawn('t6', 'darryl-implementer'))
  await $.agent.spawn(spawn('t7', 'dwight-reviewer'))
  const ui = await $.ui.mount(group('g2', [call('Agent', 't6'), call('Agent', 't7')]))
  expect((await ui.find({ type: 'Text', text: /Darryl/ }))?.text).toBe('Darryl')
  expect((await ui.find({ type: 'Text', text: /Dwight/ }))?.text).toBe('Dwight')
  await ui.unmount()
})

test('a group without a factory agent, or without call ids, stays as it is', async ($, on) => {
  engine(on)
  on('agent.spawn', () => ({ model: 'haiku', agentId: 'a8' }))
  await $.agent.spawn(spawn('t8', 'Explore'))
  await $.agent.spawn(spawn('t9', 'erin-explorer'))
  for (const calls of [[call('Bash', 'b2'), call('Agent', 't8')], [call('Bash'), call('Agent')]]) {
    const ui = await $.ui.mount(group('g3', calls))
    expect(await ui.find({ type: 'Image' })).toBeUndefined()
    expect((await ui.find({ type: 'Text' }))?.text).toBe('engine row')
    await ui.unmount()
  }
})

test('an expanded group adds no card, its rows draw their own', async ($, on) => {
  engine(on)
  on('agent.spawn', () => ({ model: 'haiku', agentId: 'a10' }))
  await $.agent.spawn(spawn('t10', 'erin-explorer'))
  const ui = await $.ui.mount(group('g4', [call('Bash', 'b3'), call('Agent', 't10')], true))
  expect(await ui.find({ type: 'Image' })).toBeUndefined()
  expect((await ui.find({ type: 'Text' }))?.text).toBe('engine row')
  await ui.unmount()
})
