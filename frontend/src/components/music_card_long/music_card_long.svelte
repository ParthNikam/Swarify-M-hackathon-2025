<script lang="ts">
	import AudioPlayer from '../audio_player/audio_player.svelte';
	import Cover from '../cover/cover.svelte';

	let {
		audio,
		title,
		gradient,
		link
	}: { audio: string; title: string; gradient: string[]; link: string } = $props();
</script>

<a href={link}>
	<div class="card__wrapper">
		<p class="title">{title ? title : "Untitled"}</p>
		<Cover {gradient} />

		<AudioPlayer {audio}></AudioPlayer>
	</div>
</a>

<style lang="scss">
	a {
		text-decoration: none;
		color: black;
	}
	.card__wrapper {
		aspect-ratio: 3/2;
		width: 100%;
		padding: 1rem 1.5rem;
		border-radius: 0.5rem;
		box-shadow: 0px 0px 8px rgba(0, 0, 0, 0.1);
		display: flex;
		flex-direction: column;
		gap: 0.5rem;
		position: relative;
		bottom: 0;
		transition: bottom 0.2s ease;
		cursor: pointer;

		&:hover {
			bottom: 5px;
		}

		.title {
			font-size: 1.2rem;
			font-weight: 500;
		}
	}
</style>
