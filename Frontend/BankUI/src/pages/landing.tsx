import { Link } from 'react-router-dom'
import './landing.css'

type Feature = {
	title: string
	description: string
}

const features: Feature[] = [
	{
		title: 'Everyday Banking',
		description: 'Manage checking, savings, and cards from one secure dashboard.',
	},
	{
		title: 'Smart Insights',
		description: 'Track spending trends and stay ahead with clear weekly summaries.',
	},
	{
		title: 'Instant Transfers',
		description: 'Move money between accounts in seconds with built-in protection.',
	},
]

const onboardingSteps = [
	'Create your profile and verify identity',
	'Link your account or card',
	'Start transacting with real-time visibility',
]

function Landing() {
	return (
		<main className="landing-page">
			<section className="hero" aria-labelledby="hero-title">
				<header className="hero-topbar">
					<p className="brand">Citibank Week Training</p>
					<Link to="/login" className="btn btn-secondary">
						Sign In
					</Link>
				</header>

				<div className="hero-content">
					<div className="hero-copy">
						<p className="hero-kicker">Modern Banking, Built For Clarity</p>
						<h1 id="hero-title">Welcome to your digital banking workspace</h1>
						<p>
							This starter landing page gives your app a clean first impression,
							with space for value messaging, onboarding, and clear user actions.
						</p>

						<div className="hero-actions">
							<Link to="/signup" className="btn btn-primary">
								Sign up
							</Link>
						</div>
					</div>
				</div>
			</section>

			<section className="onboarding" aria-label="Get started">
				<h2>Get started in three steps</h2>
				<ol>
					{onboardingSteps.map((step) => (
						<li key={step}>{step}</li>
					))}
				</ol>
			</section>
		</main>
	)
}

export default Landing
