<script lang="ts">
	import { createEventDispatcher, onDestroy } from 'svelte';
	const dispatch = createEventDispatcher();

	let isDragging = $state(false);
	let fileInput: HTMLInputElement;
	let file;
	let mediaRecorder;
	let chunks = [];
	let isRecording = $state(false);
	let audioUrl = null;

	let seconds = $state(0);
	let timer = null;
	let isRunning = $state(false);

	let formattedTime = $derived(
		`${Math.floor(seconds / 60)
			.toString()
			.padStart(2, '0')}:${(seconds % 60).toString().padStart(2, '0')}`
	);

	function startTimer() {
		if (isRunning) return;
		isRunning = true;
		timer = setInterval(() => {
			seconds += 1;
		}, 1000);
	}

	function stopTimer() {
		clearInterval(timer);
		timer = null;
		isRunning = false;
	}

	function resetTimer() {
		stopTimer();
		seconds = 0;
	}

	function handleDrop(event) {
		event.preventDefault();
		isDragging = false;
		file = event.dataTransfer.files[0];
		dispatch('upload', { file });
	}

	function handleFileInput(event) {
		file = event.target.files[0];
		dispatch('upload', { file });
	}

	async function startRecording() {
		try {
			const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
			mediaRecorder = new MediaRecorder(stream);

			chunks = [];

			mediaRecorder.ondataavailable = (e) => {
				chunks.push(e.data);
			};

			mediaRecorder.onstop = () => {
				const blob = new Blob(chunks, { type: 'audio/webm' });
				dispatch('upload', { file: new File([blob], 'recording.webm', { type: blob.type }) });
			};

			mediaRecorder.start();
			isRecording = true;
			startTimer();
		} catch (err) {
			console.error('Error accessing microphone:', err);
			alert('Microphone access denied.');
		}
	}

	function stopRecording() {
		mediaRecorder.stop();
		isRecording = false;
		stopTimer();
	}

	onDestroy(() => {
		if (mediaRecorder && mediaRecorder.state !== 'inactive') {
			mediaRecorder.stop();
		}

		stopTimer();
	});
</script>

<div
	class="upload_region dropzone {isDragging ? 'dragging' : ''}"
	on:dragover|preventDefault={() => (isDragging = true)}
	on:dragleave={() => (isDragging = false)}
	on:drop={handleDrop}
>
	<input type="file" multiple bind:this={fileInput} on:change={handleFileInput} hidden />
	{#if !isRecording}
		<div class="wrapper">
			<p class="title">Upload</p>
			<button on:click={() => fileInput.click()}>
				<img src="/icons/upload.svg" alt="upload" />
			</button>
		</div>
		<p class="subtitle">Or</p>
		<div class="wrapper">
			<p class="title">Record</p>
			<button on:click={startRecording}>
				<img src="/icons/mic.svg" alt="upload" />
			</button>
		</div>
	{:else}
		<div class="timer_wrapper">
			<p class="timer">{formattedTime}</p>
			<button
				class="stop"
				on:click={() => {
					stopRecording();
				}}>⬜ Stop</button
			>
		</div>
	{/if}
</div>

<style lang="scss">
	.upload_region {
		margin-top: 2rem;
		width: 90%;
		border: 2px dashed rgb(0, 0, 0);
		border-radius: 0.5rem;
		min-height: 300px;

		&.dragging {
			background: rgba(0, 0, 0, 0.2);
		}

		.timer_wrapper {
			display: flex;
			flex-direction: column;
			align-items: center;
			justify-content: center;
			height: 100%;
			gap: 3rem;

			.timer {
				font-size: 3rem;
				color: #db3e5f;
			}

			button {
				background: #db3e5f;
				border-radius: 0.25rem;
				border: none;
				color: white;
				padding: 0.5rem 1rem;
				font-size: 1.1rem;
				cursor: pointer;
			}
		}

		.wrapper {
			display: flex;
			flex-direction: column;
			gap: 1rem;
			align-items: center;
			margin-block: 1rem;

			.title {
				font-size: 1.5rem;
				font-weight: 500;
			}

			button {
				background: black;
				border: none;
				border-radius: 100%;
				aspect-ratio: 1;
				padding: 0.5rem;
				width: fit-content;
				cursor: pointer;

				img {
					width: 2rem;
				}
			}
		}

		.subtitle {
			font-size: 1rem;
			text-align: center;
		}
	}
</style>
