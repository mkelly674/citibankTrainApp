import './signup.css'
import { Link } from 'react-router-dom'

//const accountTypes = ['Savings', 'Current', 'Student']

function Signup() {
	return (
		<main className="auth-page" aria-labelledby="signup-title">
			<section className="auth-shell">
				<article className="auth-info">
					<p className="auth-brand">Citibank Week Training</p>
					<h1 id="signup-title">Create your account</h1>
					<p>
						Use this starter form to collect user onboarding details, account
						preferences, and consent options.
					</p>

					<ul>
						<li>Secure account onboarding flow</li>
						<li>Identity and profile capture fields</li>
						<li>Ready for validation and API integration</li>
					</ul>
				</article>

				<form className="auth-form" aria-label="Sign up form">
					<h2>Sign Up</h2>

					<label htmlFor="fullName">Name</label>
					<input id="fullName" name="fullName" type="text" placeholder="Jane Doe" />

					<label htmlFor="email">Email</label>
					<input
						id="email"
						name="email"
						type="email"
						placeholder="jane@example.com"
					/>

					<label htmlFor="password">Password</label>
					<input id="password" name="password" type="password" placeholder="********" />

					<button type="submit" className="auth-btn auth-btn-primary">
						Create account
					</button>

					<Link to="/login" type="button" className="auth-btn auth-btn-ghost">
						Already have an account? Log in
					</Link>
				</form>
			</section>
		</main>
	)
}

export default Signup
