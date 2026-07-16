import './signup.css'
import { useState } from 'react'
import type { FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'
import { loginCustomer } from '../services/bankApi'
import { useAuth } from '../context/AuthContext'

function Login() {
	const navigate = useNavigate()
	const { login } = useAuth()
	const [email, setEmail] = useState('')
	const [password, setPassword] = useState('')
	const [rememberMe, setRememberMe] = useState(false)
	const [isSubmitting, setIsSubmitting] = useState(false)
	const [errorMessage, setErrorMessage] = useState('')

	const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
		event.preventDefault()
		setErrorMessage('')

		if (!email.trim() || !password) {
			setErrorMessage('Please enter both email and password.')
			return
		}

		setIsSubmitting(true)
		try {
			const response = await loginCustomer(email.trim(), password)
			if (response.status === 'success' && response.user && response.access_token && response.refresh_token) {
				login(response.access_token, response.refresh_token, response.user, rememberMe)
				navigate('/dashboard')
				return
			}

			setErrorMessage(response.message || 'Unable to log in right now.')
		} catch (error) {
			setErrorMessage(error instanceof Error ? error.message : 'Unable to log in right now.')
		} finally {
			setIsSubmitting(false)
		}
	}

	return (
		<main className="auth-page" aria-labelledby="login-title">
			<section className="auth-shell">
				<article className="auth-info">
					<p className="auth-brand">Citibank Week Training</p>
					<h1 id="login-title">Welcome back</h1>
					<p>
						Sign in to continue to your banking workspace. This template includes
						all primary fields needed for authentication flows.
					</p>

					<ul>
						<li>Email and password entry</li>
						<li>Remember-me toggle support</li>
						<li>Forgot-password and signup CTA slots</li>
					</ul>
				</article>

				<form className="auth-form" aria-label="Log in form" onSubmit={handleSubmit}>
					<h2>Log In</h2>

					<label htmlFor="email">Email</label>
					<input
						id="email"
						name="email"
						type="email"
						placeholder="jane@example.com"
						value={email}
						onChange={(event) => setEmail(event.target.value)}
						autoComplete="email"
						required
					/>

					<label htmlFor="password">Password</label>
					<input
						id="password"
						name="password"
						type="password"
						placeholder="********"
						value={password}
						onChange={(event) => setPassword(event.target.value)}
						autoComplete="current-password"
						required
					/>

					<label className="checkbox-row" htmlFor="rememberMe">
						<input
							id="rememberMe"
							name="rememberMe"
							type="checkbox"
							checked={rememberMe}
							onChange={(event) => setRememberMe(event.target.checked)}
						/>
						Keep me signed in
					</label>

					{errorMessage ? <p className="auth-error">{errorMessage}</p> : null}

					<button type="submit" className="auth-btn auth-btn-primary" disabled={isSubmitting}>
						{isSubmitting ? 'Logging in...' : 'Log In'}
					</button>

					<button type="button" className="auth-btn auth-btn-ghost">
						Forgot password?
					</button>
				</form>
			</section>
		</main>
	)
}

export default Login
