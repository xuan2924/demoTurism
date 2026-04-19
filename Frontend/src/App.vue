<script>
export default {
  onLaunch: function () {
    console.log('App Launch')
    if (typeof document !== 'undefined') {
      const tabPaths = [
        '/pages/index/index',
        '/pages/navigation/outdoor',
        '/pages/trip/index',
        '/pages/diary/index',
      ]

      document.addEventListener('click', (event) => {
        const target = event.target
        if (!(target instanceof Element)) return

        const tabItem = target.closest('.tab-item')
        if (!tabItem || !tabItem.parentElement?.classList.contains('tabbar')) return

        const index = Array.from(tabItem.parentElement.children).filter((item) =>
          item.classList.contains('tab-item'),
        ).indexOf(tabItem)
        const url = tabPaths[index]
        if (url) uni.switchTab({ url })
      })
    }
  },
  onShow: function () {
    console.log('App Show')
  },
  onHide: function () {
    console.log('App Hide')
  },
}
</script>

<style>
page {
  background: #e7edf1;
}

.uni-tabbar,
.uni-tabbar-bottom {
  display: none !important;
}
</style>
