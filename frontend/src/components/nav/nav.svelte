<script>
	import { goto } from '$app/navigation';
	import { pb } from '$lib/pb';
	import { onMount } from 'svelte';
	import { get } from 'svelte/store';

	let user = $state();
	onMount(() => {
		user = get(pb).authStore.record;
		if (!user) goto('/login');
	});
</script>

<nav>
	<a href="/dashboard" style="text-decoration: none; color: black;">
		<p>Swarify</p>
	</a>
	<div class="left">
		{#if user}
			<p class="author"><span class="material-icons-outlined"> person </span> {user.name}</p>
			<!-- svelte-ignore event_directive_deprecated -->
			<button
				on:click={() => {
					get(pb).authStore.clear();
					goto('/login');
				}}>Sign Out</button
			>
		{:else}
			<!-- svelte-ignore event_directive_deprecated -->
			<button
				on:click={() => {
					goto('/login');
				}}>Sign In</button
			>
		{/if}
	</div>
</nav>

<style lang="scss">
	nav {
		display: flex;
		justify-content: space-between;
		width: 90%;
		margin-block: 2rem;

		p {
			font-size: 1.5rem;
			font-weight: 500;
		}

		.left {
			display: flex;
			gap: 1rem;
			align-items: center;

			button {
				border: none;
				padding: 0.5rem 1rem;
				border-radius: 0.5rem;
				font-size: 1.1rem;
				cursor: pointer;
			}
		}
	}
</style>
