<script lang="ts">
	import { backend, pb } from '$lib/pb';
	import { get } from 'svelte/store';
	import MusicCardSmall from '../../components/music_card_small/music_card_small.svelte';
	import Nav from '../../components/nav/nav.svelte';
	import Search from '../../components/search/search.svelte';
	import UploadRegion from '../../components/upload_region/upload_region.svelte';
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';

	let tab = $state('rec');

	let my_recordings = $state([]);
	let explore = $state([]);

	let modal = $state(false);

	onMount(async () => {
		// const mrRes = await fetch(`${backend}/recordings_of_user/${get(pb).authStore.record!.id}`);
		// my_recordings = await mrRes.json();
		// console.log(my_recordings);
		// const eRes = await fetch(`${backend}/recordings/all`);
		// explore = (await eRes.json()).items;
		my_recordings = (
			await get(pb)
				.collection('recordings')
				.getList(1, 100, {
					filter: `user='${get(pb).authStore.record!.id}'`
				})
		).items;

		explore = (
			await get(pb)
				.collection('recordings')
				.getList(1, 100, {
					filter: `user!='${get(pb).authStore.record!.id}'`
				})
		).items;

		console.log(my_recordings);
	});
</script>

{#if modal}
	<div class="modal">
		<div class="container">
			Please wait while we process your audio...
			<div class="loader"></div>
		</div>
	</div>
{/if}

{#if my_recordings && explore}
	<div class="dashboard__wrapper">
		<Nav></Nav>
		<UploadRegion
			on:upload={async (e) => {
				modal = true;
				const form = new FormData();
				form.append('audio_file', e.detail.file, 'recording.webm');
				form.append('user_id', get(pb).authStore.record!.id);

				const res = await fetch(`${backend}/recordings/upload`, {
					method: 'POST',
					body: form
				});

				const data = await res.json();

				modal = false;

				goto(`/recording/${data.data.id}`);
			}}
		></UploadRegion>

		<div class="tabs_wrapper">
			<!-- svelte-ignore a11y_no_static_element_interactions -->
			<div class="tabs">
				<!-- svelte-ignore a11y_click_events_have_key_events -->
				<!-- svelte-ignore a11y_no_static_element_interactions -->
				<div
					class="tab {tab == 'rec' ? 'tab--selected' : ''}"
					onclick={() => {
						tab = 'rec';
					}}
				>
					<span class="material-icons-outlined"> mic </span>My Recordings
				</div>
				<div
					class="tab {tab == 'exp' ? 'tab--selected' : ''}"
					onclick={() => {
						tab = 'exp';
					}}
				>
					<span class="material-icons-outlined"> explore </span>Explore
				</div>
			</div>
			<div class="tab_view">
				<Search></Search>

				{#if tab == 'rec'}
					<div class="cards_grid">
						{#each my_recordings as rec}
							<MusicCardSmall
								title={rec.title}
								audio="http://127.0.0.1:8090/api/files/recordings/{rec.id}/{rec.recording}"
								gradient={rec.gradient_colors}
								link="/recording/{rec.id}"
							></MusicCardSmall>
						{/each}
					</div>
				{:else}<div class="cards_grid">
						{#each explore as rec}
							<MusicCardSmall
								title={rec.title}
								audio="http://127.0.0.1:8090/api/files/recordings/{rec.id}/{rec.recording}"
								gradient={rec.gradient_colors}
								link="/recording/{rec.id}"
							></MusicCardSmall>
						{/each}
					</div>{/if}
			</div>
		</div>
	</div>
{/if}

<style lang="scss">
	.dashboard__wrapper {
		width: 100%;
		min-height: fit-content;
		height: 100%;

		display: flex;
		flex-direction: column;
		align-items: center;

		.tabs_wrapper {
			width: 90%;
			margin-top: 3rem;

			.tabs {
				display: flex;
				gap: 2rem;
				justify-content: flex-start;

				.tab {
					display: flex;
					font-size: 1.3rem;
					align-items: center;
					gap: 0.5rem;
					cursor: pointer;
					padding: 1rem;
					border-radius: 0.5rem;

					&.tab--selected {
						background: white;
						height: 100%;
						&:hover {
							background: white;
						}
					}

					transition: background 0.2s ease;

					&:hover {
						background: rgb(236, 236, 236);
					}

					box-shadow: 0px 0px 10px rgba(0, 0, 0, 0.05);

					span {
						font-size: 2rem;
					}
				}
			}

			.tab_view {
				background: white;
				padding: 2rem;
				margin-top: 1rem;
				border-radius: 0.5rem;
				box-shadow: 0px 0px 10px rgba(0, 0, 0, 0.1);

				.cards_grid {
					display: grid;
					grid-template-columns: repeat(4, 1fr);
					gap: 2rem;
					margin-top: 3rem;
				}
			}
		}
	}

	/* HTML: <div class="loader"></div> */
	.loader {
		width: 40px;
		aspect-ratio: 1;
		--c: no-repeat linear-gradient(#000 0 0);
		background:
			var(--c) 0 0,
			var(--c) 0 100%,
			var(--c) 50% 0,
			var(--c) 50% 100%,
			var(--c) 100% 0,
			var(--c) 100% 100%;
		background-size: 8px 50%;
		animation: l7-0 1s infinite;
		position: relative;
		overflow: hidden;
	}
	.loader:before {
		content: '';
		position: absolute;
		width: 8px;
		height: 8px;
		border-radius: 50%;
		background: #000;
		top: calc(50% - 4px);
		left: -8px;
		animation: inherit;
		animation-name: l7-1;
	}

	@keyframes l7-0 {
		16.67% {
			background-size:
				8px 30%,
				8px 30%,
				8px 50%,
				8px 50%,
				8px 50%,
				8px 50%;
		}
		33.33% {
			background-size:
				8px 30%,
				8px 30%,
				8px 30%,
				8px 30%,
				8px 50%,
				8px 50%;
		}
		50% {
			background-size:
				8px 30%,
				8px 30%,
				8px 30%,
				8px 30%,
				8px 30%,
				8px 30%;
		}
		66.67% {
			background-size:
				8px 50%,
				8px 50%,
				8px 30%,
				8px 30%,
				8px 30%,
				8px 30%;
		}
		83.33% {
			background-size:
				8px 50%,
				8px 50%,
				8px 50%,
				8px 50%,
				8px 30%,
				8px 30%;
		}
	}

	@keyframes l7-1 {
		20% {
			left: 0px;
		}
		40% {
			left: calc(50% - 4px);
		}
		60% {
			left: calc(100% - 8px);
		}
		80%,
		100% {
			left: 100%;
		}
	}

	.modal {
		z-index: 10;
		position: absolute;
		top: 0;
		left: 0;
		background: rgba(0, 0, 0, 0.8);
		width: 100svw;
		height: 100svh;

		.container {
			background: white;
			width: 400px;
			font-size: 1.3rem;
			text-align: center;
			display: grid;
			place-items: center;
			gap: 1rem;
			padding: 1.5rem;
			border-radius: 0.5rem;
			position: absolute;
			left: 50%;
			top: 50%;
			transform: translate(-50%, -50%);
		}
	}
</style>
