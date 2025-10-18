import PocketBase from 'pocketbase';
import { writable, type Writable } from 'svelte/store';

export const pb: Writable<PocketBase> = writable(new PocketBase('http://127.0.0.1:8090'));

export const backend = 'http://127.0.0.1:3000';
