import './dashboard.css'
import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { getCustomerBalance, deposit, withdraw, transfer } from '../services/bankApi'
import type { Account, AccountType } from '../services/bankApi'
import { useAuth } from '../context/AuthContext'
	
const recentTransactions = [
	{
		merchant: 'Metro Grocers',
		date: 'Jul 14, 2026',
		category: 'Food',
		amount: '-$84.21',
	},
	{
		merchant: 'Payroll Deposit',
		date: 'Jul 12, 2026',
		category: 'Income',
		amount: '+$3,250.00',
	},
	{
		merchant: 'City Electric',
		date: 'Jul 09, 2026',
		category: 'Utilities',
		amount: '-$112.48',
	},
]

function formatCurrency(value: number): string {
	return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(value)
}

function Dashboard() {
	const navigate = useNavigate()
	const { user, logout, getAccessToken } = useAuth()

	// ── Balance state ──────────────────────────────────────────────────────────
	const [accounts, setAccounts] = useState<Account[]>([])
	const [totalBalance, setTotalBalance] = useState<number | null>(null)
	const [isLoadingBalance, setIsLoadingBalance] = useState(true)
	const [balanceError, setBalanceError] = useState<string | null>(null)

	// ── Action form state ──────────────────────────────────────────────────────
	const [actionType, setActionType] = useState<'deposit' | 'withdraw'>('deposit')

	// ── Transfer form state ───────────────────────────────────────────────────
	const [transferFrom, setTransferFrom] = useState<AccountType>('checking')
	const [transferAmount, setTransferAmount] = useState('')
	const [isTransferring, setIsTransferring] = useState(false)
	const [transferFeedback, setTransferFeedback] = useState<{ ok: boolean; text: string } | null>(null)
	const [actionAccountType, setActionAccountType] = useState<AccountType>('checking')
	const [actionAmount, setActionAmount] = useState('')
	const [isSubmitting, setIsSubmitting] = useState(false)
	const [actionFeedback, setActionFeedback] = useState<{ ok: boolean; text: string } | null>(null)

	// ── Fetch balances ─────────────────────────────────────────────────────────
	useEffect(() => {
		if (!user?.name) return
		let cancelled = false

		const fetchBalance = async () => {
			setIsLoadingBalance(true)
			setBalanceError(null)
			try {
				const token = await getAccessToken()
				if (!token) { navigate('/login', { replace: true }); return }
				const data = await getCustomerBalance(user.name!, token)
				if (!cancelled) {
					setAccounts(data.accounts)
					setTotalBalance(data.total_balance)
				}
			} catch (err) {
				if (!cancelled) {
					setBalanceError(err instanceof Error ? err.message : 'Failed to load balances.')
				}
			} finally {
				if (!cancelled) setIsLoadingBalance(false)
			}
		}

		fetchBalance()
		return () => { cancelled = true }
	}, [user?.name, getAccessToken, navigate])

	// ── Deposit / Withdraw handler ─────────────────────────────────────────────
	const handleAction = async (e: FormEvent<HTMLFormElement>) => {
		e.preventDefault()
		setActionFeedback(null)

		const amount = parseFloat(actionAmount)
		if (!Number.isFinite(amount) || amount <= 0) {
			setActionFeedback({ ok: false, text: 'Please enter a valid amount greater than zero.' })
			return
		}

		try {
			setIsSubmitting(true)
			const token = await getAccessToken()
			if (!token) { navigate('/login', { replace: true }); return }

			const result = actionType === 'deposit'
				? await deposit(user!.name!, actionAccountType, amount, token)
				: await withdraw(user!.name!, actionAccountType, amount, token)

			// Update the affected account in-place and recalculate total.
			setAccounts((prev) => {
				const updated = prev.map((a) =>
					a.account_type === result.account.account_type ? result.account : a,
				)
				setTotalBalance(updated.reduce((sum, a) => sum + a.balance, 0))
				return updated
			})

			setActionFeedback({ ok: true, text: result.message })
			setActionAmount('')
		} catch (err) {
			setActionFeedback({
				ok: false,
				text: err instanceof Error ? err.message : 'Operation failed. Please try again.',
			})
		} finally {
			setIsSubmitting(false)
		}
	}

	// ── Transfer handler ─────────────────────────────────────────────────────
	const handleTransfer = async (e: FormEvent<HTMLFormElement>) => {
		e.preventDefault()
		setTransferFeedback(null)

		const amount = parseFloat(transferAmount)
		if (!Number.isFinite(amount) || amount <= 0) {
			setTransferFeedback({ ok: false, text: 'Please enter a valid amount greater than zero.' })
			return
		}

		const transferTo: AccountType = transferFrom === 'checking' ? 'savings' : 'checking'

		try {
			setIsTransferring(true)
			const token = await getAccessToken()
			if (!token) { navigate('/login', { replace: true }); return }

			const result = await transfer(user!.name!, transferFrom, transferTo, amount, token)

			// Replace both updated accounts in state and recalculate total.
			setAccounts((prev) => {
				const updatedMap = new Map(result.accounts.map((a) => [a.account_type, a]))
				const next = prev.map((a) => updatedMap.get(a.account_type) ?? a)
				setTotalBalance(next.reduce((sum, a) => sum + a.balance, 0))
				return next
			})

			setTransferFeedback({ ok: true, text: result.message })
			setTransferAmount('')
		} catch (err) {
			setTransferFeedback({
				ok: false,
				text: err instanceof Error ? err.message : 'Transfer failed. Please try again.',
			})
		} finally {
			setIsTransferring(false)
		}
	}

	const handleLogout = async () => {
		await logout()
		navigate('/login', { replace: true })
	}

	const checking = accounts.find((a) => a.account_type === 'checking')
	const savings = accounts.find((a) => a.account_type === 'savings')
	return (
		<main className="dashboard-page">
			<section className="dashboard-shell">
				<header className="dashboard-topbar">
					<div>
						<p className="dashboard-eyebrow">Overview</p>
						<h1>Digital Banking Dashboard</h1>
					</div>
					<div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
						{user?.email ? <span className="dashboard-eyebrow">{user.name ?? user.email}</span> : null}
						<button type="button" className="dash-btn dash-btn-ghost" onClick={handleLogout}>
							Log Out
						</button>
					</div>
				</header>

				<section className="summary-grid" aria-label="Account summary">
					{isLoadingBalance ? (
						<article className="summary-card" aria-busy="true">
							<p>Loading balances…</p>
						</article>
					) : balanceError ? (
						<article className="summary-card">
							<p role="alert">{balanceError}</p>
						</article>
					) : (
						<>
							<article className="summary-card">
								<p>Checking — Available Balance</p>
								<h2>{checking !== undefined ? formatCurrency(checking.balance) : '—'}</h2>
							</article>
							<article className="summary-card">
								<p>Savings — Available Balance</p>
								<h2>{savings !== undefined ? formatCurrency(savings.balance) : '—'}</h2>
							</article>
							{totalBalance !== null && (
								<article className="summary-card">
									<p>Total Balance</p>
									<h2>{formatCurrency(totalBalance)}</h2>
									<span>All accounts</span>
								</article>
							)}
						</>
					)}
				</section>

				<section className="dashboard-content">
					<article className="panel">
						<div className="panel-head">
							<h3>Quick Actions</h3>
							<span>Today</span>
						</div>

						<form className="transfer-form" aria-label="Deposit or withdraw funds" onSubmit={handleAction}>
							<h3>Deposit / Withdraw</h3>

							<label htmlFor="actionType">Action</label>
							<select
								id="actionType"
								value={actionType}
								onChange={(e) => {
									setActionType(e.target.value as 'deposit' | 'withdraw')
									setActionFeedback(null)
								}}
							>
								<option value="deposit">Deposit</option>
								<option value="withdraw">Withdraw</option>
							</select>

							<label htmlFor="actionAccountType">Account</label>
							<select
								id="actionAccountType"
								value={actionAccountType}
								onChange={(e) => {
									setActionAccountType(e.target.value as AccountType)
									setActionFeedback(null)
								}}
							>
								<option value="checking">Checking</option>
								<option value="savings">Savings</option>
							</select>

							<label htmlFor="actionAmount">Amount ($)</label>
							<input
								id="actionAmount"
								type="number"
								min="0.01"
								step="0.01"
								placeholder="0.00"
								value={actionAmount}
								onChange={(e) => {
									setActionAmount(e.target.value)
									setActionFeedback(null)
								}}
								required
							/>

							{actionFeedback ? (
								<p role="alert" style={{ color: actionFeedback.ok ? 'green' : 'red', margin: '0.25rem 0' }}>
									{actionFeedback.text}
								</p>
							) : null}

							<button type="submit" className="dash-btn dash-btn-primary" disabled={isSubmitting}>
								{isSubmitting ? 'Processing…' : actionType === 'deposit' ? 'Deposit' : 'Withdraw'}
							</button>
						</form>

						<hr style={{ margin: '1.5rem 0', border: 'none', borderTop: '1px solid var(--color-border, #e5e7eb)' }} />

						<form className="transfer-form" aria-label="Transfer between accounts" onSubmit={handleTransfer}>
							<h3>Transfer Between Accounts</h3>

							<label htmlFor="transferFrom">From</label>
							<select
								id="transferFrom"
								value={transferFrom}
								onChange={(e) => {
									setTransferFrom(e.target.value as AccountType)
									setTransferFeedback(null)
								}}
							>
								<option value="checking">Checking → Savings</option>
								<option value="savings">Savings → Checking</option>
							</select>

							<label htmlFor="transferAmount">Amount ($)</label>
							<input
								id="transferAmount"
								type="number"
								min="0.01"
								step="0.01"
								placeholder="0.00"
								value={transferAmount}
								onChange={(e) => {
									setTransferAmount(e.target.value)
									setTransferFeedback(null)
								}}
								required
							/>

							{transferFeedback ? (
								<p role="alert" style={{ color: transferFeedback.ok ? 'green' : 'red', margin: '0.25rem 0' }}>
									{transferFeedback.text}
								</p>
							) : null}

							<button type="submit" className="dash-btn dash-btn-primary" disabled={isTransferring}>
								{isTransferring ? 'Transferring…' : 'Transfer'}
							</button>
						</form>
					</article>

					<article className="panel">
						<div className="panel-head">
							<h3>Recent Transactions</h3>
							<button type="button" className="dash-link-btn">
								View all
							</button>
						</div>

						<div className="table-wrap" role="region" aria-label="Recent transactions">
							<table>
								<thead>
									<tr>
										<th>Merchant</th>
										<th>Date</th>
										<th>Category</th>
										<th>Amount</th>
									</tr>
								</thead>
								<tbody>
									{recentTransactions.map((transaction) => (
										<tr key={`${transaction.merchant}-${transaction.date}`}>
											<td>{transaction.merchant}</td>
											<td>{transaction.date}</td>
											<td>{transaction.category}</td>
											<td>{transaction.amount}</td>
										</tr>
									))}
								</tbody>
							</table>
						</div>
					</article>
				</section>
			</section>
		</main>
	)
}

export default Dashboard
