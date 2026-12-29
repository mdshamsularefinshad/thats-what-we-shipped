export type Run = {
  agentId: string
  member: string
  task: string
  status: 'working' | 'done' | 'failed' | 'stopped'
  findings: string[]
  // What the agent says to Michael, when the report opens with it.
  quote?: string
}

declare module 'claude-code' {
  interface PluginState {
    // Keyed by the tool_use_id of the call that started or continued the agent.
    'factory-faces': { runs: Shaped<Record<string, Run>> }
  }
}
