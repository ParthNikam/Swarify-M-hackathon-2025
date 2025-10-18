<script lang="ts">
	let { gradient }: { gradient: string[] } = $props();
</script>

<div
	class="cover"
	style="
    --c0: {gradient[0]};
    --c1: {gradient[1]};
    --c2: {gradient[2]};
    "
></div>

<style lang="scss">
	.cover {
		aspect-ratio: 1;
		background: linear-gradient(-45deg, var(--c0), var(--c1), var(--c2));
		width: 100%;
		border-radius: 0.2rem;
		margin-block: 0.3rem;
	}
</style>
