export const authService = {
  register: async (payload: { full_name: string; email: string; phone_number: string; password: string }) => {
    const response = await fetch('/api/auth/register', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
    const data = await response.json()
    if (!response.ok) throw new Error(data.detail || 'Registration failed')
    return data
  },
}
