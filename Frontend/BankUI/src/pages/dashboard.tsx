import './dashboard.css'

const accountSummary = [
	{ label: 'Available Balance', value: '$42,360.22', delta: '+2.6% this month' },
	{ label: 'Monthly Spend', value: '$4,812.09', delta: '-8.1% vs last month' },
	{ label: 'Savings Goal', value: '$14,500 / $20,000', delta: '72% complete' },
]

const quickActions = [
	'Transfer Money',
	'Pay Bills',
	'Request Statement',
	'Card Controls',
]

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

function Dashboard() {
	return (
		<main className="dashboard-page">
			<section className="dashboard-shell">
				<header className="dashboard-topbar">
					<div>
						<p className="dashboard-eyebrow">Overview</p>
						<h1>Digital Banking Dashboard</h1>
					</div>
					<button type="button" className="dash-btn dash-btn-primary">
						Add Beneficiary
					</button>
				</header>

				<section className="summary-grid" aria-label="Account summary">
					{accountSummary.map((item) => (
						<article key={item.label} className="summary-card">
							<p>{item.label}</p>
							<h2>{item.value}</h2>
							<span>{item.delta}</span>
						</article>
					))}
				</section>

				<section className="dashboard-content">
					<article className="panel">
						<div className="panel-head">
							<h3>Quick Actions</h3>
							<span>Today</span>
						</div>
						<div className="action-grid">
							{quickActions.map((action) => (
								<button key={action} type="button" className="dash-btn dash-btn-ghost">
									{action}
								</button>
							))}
						</div>

						<form className="transfer-form" aria-label="Transfer form">
							<h3>Transfer Funds</h3>
							<label htmlFor="toAccount">To account</label>
							<input
								id="toAccount"
								type="text"
								placeholder="Enter account number"
							/>

							<label htmlFor="amount">Amount</label>
							<input id="amount" type="number" placeholder="0.00" />

							<button type="submit" className="dash-btn dash-btn-primary">
								Continue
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
