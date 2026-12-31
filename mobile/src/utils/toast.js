import { toast } from 'frappe-ui'

// The toast API differs between frappe-ui versions, so keep every call to it
// here. Pages can then stay the same on all version branches.
export function showSuccess(message) {
  toast.success(message)
}

export function showError(message) {
  toast.error(message)
}
