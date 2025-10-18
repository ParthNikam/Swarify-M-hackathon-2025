<script lang="ts">
	import { onMount } from 'svelte';
	import AudioPlayer from '../../../components/audio_player/audio_player.svelte';
	import Cover from '../../../components/cover/cover.svelte';
	import Nav from '../../../components/nav/nav.svelte';
	import { backend, pb } from '$lib/pb';
	import { get } from 'svelte/store';

	// let gradient = ['#000', '#bbb', '#fff'];

	export let data;
	let recording;
	let user;
	let title;

	onMount(async () => {
		recording = await get(pb).collection('recordings').getOne(data.id);

		user = await get(pb).collection('users').getOne(recording.user);
	});
</script>

{#if recording && user}
	<div class="analysis_wrapper">
		<Nav></Nav>
		<div class="header_wrapper">
			<div class="cover__wrapper">
				<Cover gradient={recording.gradient_colors} />
			</div>

			<div class="right">
				<div class="row">
					{#if recording.title}
						<p class="title">{recording.title}</p>
					{:else if !recording.title && user.id == get(pb).authStore.record?.id}
						<div class="inp">
							<input type="text" placeholder="Title" bind:value={title} />
							<button
								class="save"
								on:click={async () => {
									await get(pb).collection('recordings').update(recording.id, {
										title
									});

									window.location.reload();
								}}>Save</button
							>
						</div>
					{:else}
						<p class="title">Untitled</p>
					{/if}
					<button>Publish</button>
				</div>
				<a href="/profile/{user.id}" style="color: black; text-decoration: none;">
					<p class="author"><span class="material-icons-outlined"> person </span> {user.name}</p>
				</a>
				<AudioPlayer
					audio="http://127.0.0.1:8090/api/files/recordings/{recording.id}/{recording.recording}"
				/>
			</div>
		</div>

		<div class="info_view">
			<!-- <div class="metadata">
				<p class="title">Metadata</p>

				<div class="container">
					<label>Raga</label>
					<input type="text" />
				</div>

				<div class="container">
					<label>Genre</label>
					<input type="text" />
				</div>

				<div class="container">
					<label>Place of Origin</label>
					<input type="text" />
				</div>
			</div> -->
			<div class="swar_lipi">
				<p class="title">Swar Lipi</p>
			</div>
		</div>

		<div class="graph_view">
			<div class="p">
				<p>Pitch Curve</p>
				<img
					class="pitch_curve"
					src="http://127.0.0.1:8090/api/files/recordings/{recording.id}/{recording.pitch_graph}"
					alt="pitch"
				/>
			</div>
			<div class="s">
				<p>Spectogram</p>
				<img
					class="spectogram"
					src="http://127.0.0.1:8090/api/files/recordings/{recording.id}/{recording.spectogram}"
					alt="spectogram"
				/>
			</div>
		</div>
	</div>
{/if}

<style lang="scss">
	.analysis_wrapper {
		display: flex;
		align-items: center;
		flex-direction: column;

		.graph_view {
			display: flex;
			gap: 2rem;
			justify-content: space-between;
			width: 90%;
			margin-top: 5rem;

			div {
				width: 50%;
				border-radius: 0.5rem;
				outline: 2px solid black;
				p {
					text-align: center;
					font-size: 1.2rem;
					font-weight: 400;
				}
				img {
					width: 100%;
				}
			}
		}

		.header_wrapper {
			width: 90%;
			display: flex;
			gap: 1rem;
			height: fit-content;
			align-items: center;

			.row {
				display: flex;
				justify-content: space-between;

				.inp {
					display: flex;

					gap: 0.5rem;

					input {
						padding: 0.5rem 0.5rem;
					}
				}

				button,
				.inp button {
					background: black;
					border: none;
					border-radius: 0.3rem;
					padding: 0.75rem 1rem;
					cursor: pointer;
					color: white;
					font-size: 1rem;

					span {
						color: white;
					}
				}
			}

			.cover__wrapper {
				flex: 1;
				max-width: 150px;
			}

			.right {
				display: flex;
				flex-direction: column;
				align-items: space-between;
				gap: 1rem;
				flex: 2;

				.title {
					font-size: 1.5rem;
				}

				.author {
					font-size: 1.2rem;
					display: flex;
					gap: 0.5rem;
				}
			}
		}

		.info_view {
			width: 90%;
			display: flex;
			gap: 2rem;

			margin-top: 1rem;

			.metadata {
				flex: 1;
				background: rgb(231, 231, 231);
				border-radius: 0.5rem;
				position: relative;
				box-shadow: 0px 0px 5px rgba(0, 0, 0, 0.05);

				.container {
					width: 80%;
					margin-inline: auto;
					margin-bottom: 1.5rem;
					display: flex;
					flex-direction: column;

					gap: 0.5rem;
					label {
						font-size: 0.9rem;
					}

					input {
						background: #f7f7f7;
						border: none;
						border-radius: 0.25rem;
						padding: 0.5rem 1rem;
						outline: 1px solid black;
					}
				}
			}

			.swar_lipi {
				flex: 2;
				background: #fff;
				border-radius: 0.5rem;
				box-shadow: 0px 0px 5px rgba(0, 0, 0, 0.05);
			}

			.title {
				font-size: 1.2rem;
				padding: 1rem;
				font-weight: 500;
				text-align: center;
			}
		}
	}
</style>
