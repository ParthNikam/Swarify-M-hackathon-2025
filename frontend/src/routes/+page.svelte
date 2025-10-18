<script>
	import { onMount } from 'svelte';
	import MusicCardLong from '../components/music_card_long/music_card_long.svelte';
	import Search from '../components/search/search.svelte';
	import { backend } from '$lib/pb';
	import { goto } from '$app/navigation';

	let data = $state();

	onMount(async () => {
		const res = await fetch(`${backend}/recordings/all`);
		data = await res.json();
		console.log(data.items);
	});
</script>

<div class="home__wrapper">
	<nav>
		<div class="wrap">
			<button
				on:click={() => {
					goto('/login');
				}}>Sign In</button
			>
			<button
				on:click={() => {
					goto('/register');
				}}>Sign Up</button
			>
		</div>
	</nav>
	<p class="home__title">Swarify</p>
	<div class="home__main">
		<div class="search__wrapper">
			<Search />
		</div>
		<div class="main__grid">
			{#if data}
				{#each data.items as music}
					<MusicCardLong
						title={music.title}
						audio={music.file_url}
						link="/recording/{music.id}"
						gradient={music.gradient_colors}
					></MusicCardLong>
				{/each}
			{/if}
		</div>
	</div>
</div>

<style lang="scss">
	.home__wrapper {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 4.5rem;

		nav {
			align-self: end;
			margin-right: 5%;
			margin-top: 2rem;

			.wrap {
				display: flex;
				gap: 1rem;
			}

			button {
				border: none;
				background: black;
				color: white;
				border-radius: 0.3rem;
				font-size: 1.2rem;
				padding: 0.5rem 1rem;
				cursor: pointer;

				&:nth-child(2) {
					background: transparent;
					color: black;
					font-weight: 500;
					border: 2px solid black;
				}
			}
		}

		.home__title {
			font-size: 5rem;
			font-weight: 600;
			text-align: center;
		}

		.home__main {
			background: white;
			width: 90%;
			height: fit-content;

			display: flex;
			flex-direction: column;
			align-items: center;
			padding: 2rem;
			border-radius: 0.7rem;

			box-shadow: 0px 0px 30px rgba(0, 0, 0, 0.1);

			.search__wrapper {
				width: 90%;
			}

			.main__grid {
				width: 90%;
				margin-top: 2rem;
				display: grid;
				grid-template-columns: repeat(4, 1fr);
				gap: 2rem;
			}
		}
	}
</style>
