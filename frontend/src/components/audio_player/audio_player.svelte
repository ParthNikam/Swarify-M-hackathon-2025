<script lang="ts">
	import { onMount, onDestroy } from 'svelte';
	import WaveSurfer, { type WaveSurferOptions } from 'wavesurfer.js';

	let { audio }: { audio: string } = $props();
	let audioPlaying = $state(false);
	let container: HTMLDivElement;
	let wavesurfer: WaveSurfer;

	const options: WaveSurferOptions = {
		container: '',
		waveColor: '#C7C7C7',
		progressColor: '#1B1B1B',
		cursorColor: '#000000',
		height: 40,
		normalize: true,
		barWidth: 3,
		barGap: 0,
		barRadius: 0
	};

	onMount(() => {
		options.container = container;
		wavesurfer = WaveSurfer.create(options);

		wavesurfer.load(audio);

		audioPlaying = wavesurfer.isPlaying();
	});

	onDestroy(() => {
		if (wavesurfer) {
			wavesurfer.destroy();
		}
	});

	function playPause() {
		wavesurfer.playPause();
		audioPlaying = wavesurfer.isPlaying();
	}
</script>

<div class="audio_player">
	<button on:click={playPause}>
		{#if audioPlaying}
			<svg
				width="24"
				height="24"
				viewBox="0 0 24 24"
				fill="none"
				xmlns="http://www.w3.org/2000/svg"
			>
				<path
					d="M12 22C17.5228 22 22 17.5228 22 12C22 6.47715 17.5228 2 12 2C6.47715 2 2 6.47715 2 12C2 17.5228 6.47715 22 12 22Z"
					stroke="black"
					stroke-width="2"
					stroke-linecap="round"
					stroke-linejoin="round"
				/>
				<path
					d="M10 15V9"
					stroke="black"
					stroke-width="2"
					stroke-linecap="round"
					stroke-linejoin="round"
				/>
				<path
					d="M14 15V9"
					stroke="black"
					stroke-width="2"
					stroke-linecap="round"
					stroke-linejoin="round"
				/>
			</svg>
		{:else}
			<svg
				width="25"
				height="25"
				viewBox="0 0 25 25"
				fill="none"
				xmlns="http://www.w3.org/2000/svg"
			>
				<path
					d="M12.6574 22.0686C18.1803 22.0686 22.6574 17.5915 22.6574 12.0686C22.6574 6.54576 18.1803 2.0686 12.6574 2.0686C7.13456 2.0686 2.65741 6.54576 2.65741 12.0686C2.65741 17.5915 7.13456 22.0686 12.6574 22.0686Z"
					stroke="black"
					stroke-width="2"
					stroke-linecap="round"
					stroke-linejoin="round"
				/>
				<path
					d="M10.6574 8.0686L16.6574 12.0686L10.6574 16.0686V8.0686Z"
					stroke="black"
					stroke-width="2"
					stroke-linecap="round"
					stroke-linejoin="round"
				/>
			</svg>
		{/if}
	</button>
	<div bind:this={container} class="player"></div>
</div>

<style lang="scss">
	.audio_player {
		display: flex;
		gap: 0.5rem;
		width: 100%;

		button {
			background: transparent;
			border: none;
			cursor: pointer;
			width: 2rem;
			aspect-ratio: 1;

			* {
				width: 100%;
				height: 100%;
			}
		}

		.player {
			width: 100%;
		}
	}
</style>
