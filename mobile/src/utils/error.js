// Turn an error from a frappe-ui resource into plain text for the user.
export function getErrorMessage(error) {
  const message =
    typeof error === 'string' ? error : error?.messages?.[0] || error?.message
  return (
    String(message || '').replace(/<[^>]*>/g, '') ||
    'Something went wrong. Please try again.'
  )
}
