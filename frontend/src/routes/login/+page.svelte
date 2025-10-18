<script lang="ts">
	import { goto } from '$app/navigation';
	import { pb } from '$lib/pb';
	import { get } from 'svelte/store';

	let email: string;
	let password: string;

	async function handleLogin() {
		try {
			await get(pb).collection('users').authWithPassword(email, password);
			console.log(get(pb).authStore.record!.id)
			goto("/dashboard");
		} catch {
			alert('Invalid password');
		}
	}
</script>

<div class="login_wrapper">
	<div class="left">
		<p class="title">Sign In</p>
		<form
			on:submit={async (e) => {
				await handleLogin();
			}}
		>
			<input type="email" placeholder="Email" required bind:value={email} />
			<input type="password" placeholder="Password" required bind:value={password} />
			<a href="/register">Don't have an account? Sign Up</a>
			<button>Continue</button>
		</form>
	</div>

	<div class="right">
		<img src="login_bg.jpg" alt="login_bg" />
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

			form {
				display: flex;
				flex-direction: column;
				justify-content: center;
			}
			margin-left: 1rem;

			.title {
				font-size: 4rem;
				margin-bottom: 1rem;
				width: 100%;
				text-align: center;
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

			input:-webkit-autofill {
				box-shadow: 0 0 0px 1000px white inset !important;
				-webkit-box-shadow: 0 0 0px 1000px white inset !important;
				-webkit-text-fill-color: #000 !important;
				transition: background-color 5000s ease-in-out 0s;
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
