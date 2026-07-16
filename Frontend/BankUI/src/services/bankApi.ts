const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:5000'

type HttpMethod = 'GET' | 'POST'

export type AccountType = 'checking' | 'savings' | 'current'

export interface Account {
  _id?: string
  account_id?: number
  owner_username: string
  account_type: 'checking' | 'savings'
  balance: number
}

export interface ApiResponse<T> {
  status: 'success' | 'error'
  message?: string
  [key: string]: unknown
  data?: T
}

export interface LoginUser {
  account_id?: number
  name?: string
  email: string
}

export interface LoginResponse {
  status: 'success' | 'error'
  message: string
  access_token?: string
  refresh_token?: string
  user?: LoginUser
}

export interface RefreshResponse {
  status: 'success' | 'error'
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}

async function apiRequest<T>(path: string, method: HttpMethod, body?: unknown, token?: string): Promise<T> {
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  })

  const payload = await response.json()

  if (!response.ok) {
    throw new Error(payload.message ?? 'Request failed')
  }

  return payload as T
}

export async function getCustomerAccounts(username: string, token: string): Promise<{ status: string; accounts: Account[] }> {
  return apiRequest(`/api/customers/${encodeURIComponent(username)}/accounts`, 'GET', undefined, token)
}

export async function getCustomerBalance(username: string, token: string): Promise<{ status: string; total_balance: number; accounts: Account[] }> {
  return apiRequest(`/api/customers/${encodeURIComponent(username)}/balance`, 'GET', undefined, token)
}

export async function getAccountBalance(username: string, accountType: AccountType, token: string): Promise<{ status: string; account: Account }> {
  return apiRequest(
    `/api/customers/${encodeURIComponent(username)}/accounts/${encodeURIComponent(accountType)}/balance`,
    'GET',
    undefined,
    token,
  )
}

export async function deposit(username: string, accountType: AccountType, amount: number, token: string): Promise<{ status: string; message: string; account: Account }> {
  return apiRequest(
    `/api/customers/${encodeURIComponent(username)}/accounts/${encodeURIComponent(accountType)}/deposit`,
    'POST',
    { amount },
    token,
  )
}

export async function withdraw(username: string, accountType: AccountType, amount: number, token: string): Promise<{ status: string; message: string; account: Account }> {
  return apiRequest(
    `/api/customers/${encodeURIComponent(username)}/accounts/${encodeURIComponent(accountType)}/withdraw`,
    'POST',
    { amount },
    token,
  )
}

export async function transfer(
  username: string,
  fromAccountType: AccountType,
  toAccountType: AccountType,
  amount: number,
  token: string,
): Promise<{ status: string; message: string; accounts: Account[] }> {
  return apiRequest(`/api/customers/${encodeURIComponent(username)}/transfer`, 'POST', {
    from_account_type: fromAccountType,
    to_account_type: toAccountType,
    amount,
  }, token)
}

export async function refreshAccessToken(refreshToken: string): Promise<RefreshResponse> {
  return apiRequest('/api/auth/refresh', 'POST', { refresh_token: refreshToken })
}

export async function logoutUser(refreshToken: string): Promise<void> {
  await fetch(`${API_BASE_URL}/api/auth/logout`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: refreshToken }),
  })
}

export async function loginCustomer(email: string, password: string): Promise<LoginResponse> {
  return apiRequest('/api/customers/login', 'POST', {
    email,
    password,
  })
}
