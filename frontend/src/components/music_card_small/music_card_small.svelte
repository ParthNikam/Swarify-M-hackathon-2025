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
		<div class="cover__wrapper">
			<Cover {gradient} />
		</div>
		<div class="right">
			<p class="title">{title ? title : "Untitled"}</p>
			<AudioPlayer {audio}></AudioPlayer>
		</div>
	</div>
</a>

<style lang="scss">
	a {
		text-decoration: none;
		color: black;
	}
	.card__wrapper {
		aspect-ratio: 6/2;
		width: 100%;
		padding: 0.25rem 0.5rem;
		border-radius: 0.5rem;
		box-shadow: 0px 0px 8px rgba(0, 0, 0, 0.1);

		display: flex;
		gap: 0.75rem;
		align-items: center;

		position: relative;
		bottom: 0;
		transition: bottom 0.2s ease;
		cursor: pointer;

		&:hover {
			bottom: 5px;
		}

		.right {
			flex: 2;
			display: flex;
			flex-direction: column;
			gap: 0.5rem;
		}

		.title {
			font-size: 1.2rem;
			font-weight: 500;
		}

		.cover__wrapper {
			flex: 1;
		}
	}
</style>
