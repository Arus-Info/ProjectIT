import { toast } from 'frappe-ui'

// The toast API differs between frappe-ui versions, so keep every call to it
// here. Pages can then stay the same on all version branches.
export function showSuccess(message) {
  toast({
    title: 'Success',
    text: message,
    icon: 'check-circle',
    position: 'bottom-center',
    iconClasses: 'text-blue-500',
  })
}

export function showError(message) {
  toast({
    title: 'Error',
    text: message,
    icon: 'alert-circle',
    position: 'bottom-center',
    iconClasses: 'text-red-500',
  })
}
