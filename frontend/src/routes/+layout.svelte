<script lang="ts">
	import favicon from '$lib/assets/favicon.svg';
	import PocketBase from 'pocketbase';

	import { pb } from '$lib/pb';
	import { onMount } from 'svelte';

	let { children } = $props();

	onMount(() => {
		pb.set(new PocketBase('http://127.0.0.1:8090/'));
	});
</script>

<svelte:head>
	<link rel="icon" href={favicon} />
</svelte:head>

{@render children?.()}
