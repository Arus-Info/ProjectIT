import router from '@/router'
import { createResource } from 'frappe-ui'
import { session } from './session'

export const userResource = createResource({
  url: 'frappe.auth.get_logged_user',
  cache: 'projectit-user',
  onError(error) {
    if (error && error.exc_type === 'AuthenticationError') {
      session.user = null
      router.push({ name: 'Login' })
    }
  },
})
