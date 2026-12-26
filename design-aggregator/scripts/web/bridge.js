(() => {
  const extent = () => document.documentElement.scrollHeight - innerHeight
  let target
  addEventListener('scroll', () => {
    if (Math.abs(scrollY - target) < 1 || extent() <= 0) return
    target = undefined
    parent.postMessage({scroll: Math.max(0, Math.min(1, scrollY / extent()))}, '*')
  })
  addEventListener('message', ({source, data}) => {
    if (source !== parent || parent === window) return
    if (data === 'replay') {
      for (const animation of document.getAnimations()) {
        animation.currentTime = 0
        animation.play()
      }
    } else if (Number.isFinite(data?.scroll) && data.scroll >= 0 && data.scroll <= 1) {
      target = data.scroll * Math.max(0, extent())
      scrollTo({top: target, behavior: 'instant'})
    }
  })
})()
