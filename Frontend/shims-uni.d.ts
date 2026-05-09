/// <reference types='@dcloudio/types' />
/// <reference types='vite/client' />
import 'vue'

declare const __BACKEND_API_BASE__: string

declare module '@vue/runtime-core' {
  type Hooks = App.AppInstance & Page.PageInstance;

  interface ComponentCustomOptions extends Hooks {

  }
}
