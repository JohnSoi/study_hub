/**
 * Точка входа Vue-приложения StudyHub.
 */
import { createPinia } from "pinia";
import { createApp, watch, type App as VueApp } from "vue";

import App from "./App.vue";
import { setSessionExpiredHandler } from "./api/client";
import { i18n } from "./i18n";
import { initSentry } from "./observability/sentry";
import { applyDocumentTitle, router } from "./router";
import { useAuthStore } from "./stores/auth";
import { useUiStore } from "./stores/ui";
import "./style.css";

const pinia = createPinia();
const app: VueApp<Element> = createApp(App);

app.use(pinia);
app.use(i18n);
app.use(router);

const auth = useAuthStore(pinia);
const ui = useUiStore(pinia);

watch(
  () => ui.locale,
  () => {
    applyDocumentTitle(router.currentRoute.value.meta.titleKey);
  },
);

setSessionExpiredHandler(() => {
  auth.handleSessionExpired();
  const currentName: unknown = router.currentRoute.value.name;

  if (currentName !== "login") {
    void router.replace({
      name: "login",
      query: {
        redirect: router.currentRoute.value.fullPath,
        sessionExpired: "1",
      },
    });
  }
});

/**
 * Дожидается начальной навигации (включая восстановление сессии) и монтирует приложение.
 *
 * @returns Промис, завершающийся после монтирования приложения.
 * @throws Не выбрасывает исключений.
 * @remarks Восстановление сессии выполняет глобальный guard маршрутизатора.
 * @example
 * await bootstrap();
 */
async function bootstrap(): Promise<void> {
  await initSentry(app, router);
  await router.isReady();
  app.mount("#app");
}

void bootstrap();
