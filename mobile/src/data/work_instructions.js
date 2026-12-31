import { createResource } from 'frappe-ui'

export async function get_instructions(project_name) {
  const instructions = createResource({
    url: 'projectit.api.get_instructions',
    makeParams() {
      return {
        project_name: project_name,
      }
    },
  })
  return await instructions.fetch()
}
