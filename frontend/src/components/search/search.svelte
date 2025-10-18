<div class="search">
	<input type="text" placeholder="Search..."/>
	<span class="icon"
		><svg width="40" height="41" viewBox="0 0 40 41" fill="none" xmlns="http://www.w3.org/2000/svg">
			<path
				d="M18.3333 32.1667C25.6971 32.1667 31.6667 26.1971 31.6667 18.8333C31.6667 11.4695 25.6971 5.5 18.3333 5.5C10.9695 5.5 5 11.4695 5 18.8333C5 26.1971 10.9695 32.1667 18.3333 32.1667Z"
				stroke="black"
				stroke-width="3.33333"
				stroke-linecap="round"
				stroke-linejoin="round"
			/>
			<path
				d="M35 35.4998L27.75 28.2498"
				stroke="black"
				stroke-width="3.33333"
				stroke-linecap="round"
				stroke-linejoin="round"
			/>
		</svg>
	</span>
</div>

<style lang="scss">
	.search {
		display: flex;
		align-items: center;
		justify-content: center;
		background: #f5f5f5;
		border-radius: 1000px;
		padding: 0.7rem 1rem;
        width: 100%;

		input {
			border: none;
			outline: none;
			background: transparent;
			width: 95%;
			font-size: 1.2rem;
		}

		span {
			cursor: pointer;
            svg {
                width: 100%;
            }
            width: 2rem;
		}
	}
</style>
