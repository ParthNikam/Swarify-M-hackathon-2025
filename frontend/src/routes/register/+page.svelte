<script lang="ts">
	import { goto } from '$app/navigation';
	import { pb } from '$lib/pb';
	import { get } from 'svelte/store';

	let email: string;
	let name: string;
	let password: string;
	let passwordConfirm: string;

	async function handleRegister() {
		try {
			await get(pb).collection('users').create({
				email,
				name,
				password,
				passwordConfirm
			});
			goto('/login');
		} catch {
			alert('User already exists!');
		}
	}
</script>

<div class="login_wrapper">
	<div class="right">
		<img src="register_bg.jpg" alt="login_bg" />
	</div>

	<div class="left">
		<p class="title">Sign Up</p>
		<form
			on:submit={async (e) => {
				await handleRegister();
			}}
		>
			<input type="text" placeholder="Username" required bind:value={name} />
			<input type="email" placeholder="Email" required bind:value={email} />
			<input type="password" placeholder="Password" minlength="8" required bind:value={password} />
			<input
				type="password"
				placeholder="Confirm Password"
				minlength="8"
				required
				bind:value={passwordConfirm}
			/>
			<a href="/register">Already have an account? Sign In</a>
			<button>Continue</button>
		</form>
	</div>
</div>

<style lang="scss">
	.login_wrapper {
		display: flex;
		height: 100svh;
		overflow: hidden;

		.left {
			width: 30%;
			height: 100%;
			display: flex;
			flex-direction: column;
			justify-content: center;

			background: #f5f5f5;

			.title {
				font-size: 4rem;
				margin-bottom: 1rem;
				width: 100%;
				text-align: center;
			}

			form {
				display: flex;
				flex-direction: column;
				justify-content: center;
			}

			input {
				border: none;
				outline: none;
				padding: 1rem 2rem;
				background: white;
				font-size: 1.2rem;
				border-radius: 2rem;
				margin-block: 0.5rem;
				margin-inline: auto;
				width: 90%;
			}

			input:-webkit-autofill {
				box-shadow: 0 0 0px 1000px white inset !important;
				-webkit-box-shadow: 0 0 0px 1000px white inset !important;
				-webkit-text-fill-color: #000 !important;
				transition: background-color 5000s ease-in-out 0s;
			}

			a {
				text-decoration: none;
				width: 100%;
				text-align: right;
				padding-right: 1.7rem;
				margin-top: 0.5rem;
				margin-bottom: 1rem;
				font-size: 0.9rem;
				cursor: pointer;
			}

			button {
				width: 60%;
				background: black;
				color: white;
				border: none;
				padding: 0.5rem 1rem;
				border-radius: 2rem;
				font-size: 1.2rem;
				margin-top: 1rem;
				margin-inline: auto;
				cursor: pointer;
			}
		}

		.right {
			width: 70%;

			img {
				object-fit: contain;
			}
		}
	}
</style>
