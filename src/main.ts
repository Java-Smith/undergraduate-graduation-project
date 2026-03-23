import { createApp } from 'vue';
import ElementPlus from 'element-plus';
import 'element-plus/dist/index.css';
import './style.css';

import App from './App.vue';
import router from './router';
import { createPinia } from 'pinia';

const app = createApp(App);

app.use(ElementPlus);
// 将路由注入到应用中，支持 URL 级页面跳转
app.use(router);
// 全局 Pinia（用于跨页面自选状态联动）
app.use(createPinia());
app.mount('#app');

