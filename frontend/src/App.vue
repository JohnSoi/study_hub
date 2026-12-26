<script setup lang="ts">
import { RouterView } from "vue-router";

import AppFooter from "./components/AppFooter.vue";
import AppHeader from "./components/AppHeader.vue";
import { useUiStore } from "./stores/ui";

useUiStore();
</script>

<template>
  <div class="flex min-h-screen flex-col bg-slate-50 text-slate-900 transition-colors dark:bg-slate-950 dark:text-slate-100">
    <AppHeader />
    <main class="mx-auto w-full max-w-6xl flex-1 px-4 py-10 sm:px-6">
      <RouterView />
    </main>
    <AppFooter />
  </div>
</template>
