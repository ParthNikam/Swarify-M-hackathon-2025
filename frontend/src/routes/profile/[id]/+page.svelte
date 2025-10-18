<script>
	import { onMount } from 'svelte';
	import MusicCardSmall from '../../../components/music_card_small/music_card_small.svelte';
	import Nav from '../../../components/nav/nav.svelte';
	import Search from '../../../components/search/search.svelte';
	import { get } from 'svelte/store';
	import { pb } from '$lib/pb';

	export let data;

	let user;
	let recordings;

	function formatDateWithSuffix(dateStr) {
		const date = new Date(dateStr);
		const day = date.getUTCDate();
		const month = date.toLocaleString('en-GB', { month: 'long' });
		const year = date.getUTCFullYear();

		// Get ordinal suffix
		const suffix = (d) => {
			if (d > 3 && d < 21) return 'th';
			switch (d % 10) {
				case 1:
					return 'st';
				case 2:
					return 'nd';
				case 3:
					return 'rd';
				default:
					return 'th';
			}
		};

		return `${day}${suffix(day)} ${month} ${year}`;
	}

	onMount(async () => {
		user = await get(pb).collection('users').getOne(data.id);
		recordings = (
			await get(pb)
				.collection('recordings')
				.getList(1, 100, {
					filter: `user='${user.id}'`
				})
		).items;
	});
</script>

{#if user && recordings}
	<div class="profile_wrapper">
		<Nav />

		<div class="row">
			<div class="left">
				<p class="author"><span class="material-icons-outlined"> person </span> {user.name}</p>
				<p class="contributing">Contributing since {formatDateWithSuffix(user.created)}</p>
			</div>
			<div class="right">
				<button>Follow +</button>
				<p>32 Followers</p>
			</div>
		</div>

		<div class="wrapper">
			<p class="title">Recordings (25)</p>
			<Search />
			<div class="cards_grid">
				{#each recordings as rec}
					<MusicCardSmall
						title={rec.title}
						audio="http://127.0.0.1:8090/api/files/recordings/{rec.id}/{rec.recording}"
						gradient={rec.gradient_colors}
						link="/recording/{rec.id}"
					></MusicCardSmall>
				{/each}
			</div>
		</div>
	</div>
{/if}

<style lang="scss">
	.profile_wrapper {
		display: flex;
		flex-direction: column;
		align-items: center;

		.row {
			width: 90%;
			display: flex;
			justify-content: space-between;
			align-items: center;

			.left {
				display: flex;
				flex-direction: column;
				gap: 0.3rem;

				.author {
					display: flex;
					gap: 0.7rem;
					font-size: 1.4rem;
					align-items: center;
					span {
						font-size: 2rem;
					}
				}

				.contributing {
					font-size: 1.2rem;
					font-weight: 500;
				}
			}

			.right {
				display: flex;
				flex-direction: column;
				gap: 0.3rem;

				button {
					background: black;
					color: white;
					border: none;
					border-radius: 0.3rem;
					padding: 0.5rem 1rem;
					font-size: 1.2rem;
				}

				p {
					font-size: 1.2rem;
					font-weight: 500;
				}
			}
		}

		.wrapper {
			width: 90%;
			background: white;
			border-radius: 0.5rem;
			box-shadow: 0px 0px 10px rgba(0, 0, 0, 0.05);
			margin-top: 3rem;
			padding: 2rem;

			.title {
				font-size: 1.5rem;
				margin-bottom: 1rem;
				font-weight: 500;
			}

			.cards_grid {
				margin-top: 2rem;
				display: grid;
				grid-template-columns: repeat(4, 1fr);
				gap: 1rem;
			}
		}
	}
</style>
