/**
 * Точка входа Vue-приложения StudyHub.
 */
import { createPinia } from "pinia";
import { createApp, type App as VueApp } from "vue";

import App from "./App.vue";
import { i18n } from "./i18n";
import "./style.css";

const app: VueApp<Element> = createApp(App);

app.use(createPinia());
app.use(i18n);
app.mount("#app");
