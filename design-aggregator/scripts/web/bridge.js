(() => {
  const extent = () => document.documentElement.scrollHeight - innerHeight
  // Finished CSS animations without fill drop out of getAnimations().
  const motion = new Set()
  function rememberMotion() {
    for (const animation of document.getAnimations()) motion.add(animation)
  }
  addEventListener('animationstart', rememberMotion, true)
  addEventListener('load', rememberMotion)
  let target
  addEventListener('scroll', () => {
    if (Math.abs(scrollY - target) < 1 || extent() <= 0) return
    target = undefined
    parent.postMessage({scroll: Math.max(0, Math.min(1, scrollY / extent()))}, '*')
  })
  addEventListener('message', ({source, data}) => {
    if (source !== parent || parent === window) return
    if (data === 'replay') {
      rememberMotion()
      for (const animation of motion) {
        animation.currentTime = 0
        animation.play()
      }
    } else if (Number.isFinite(data?.scroll) && data.scroll >= 0 && data.scroll <= 1) {
      target = data.scroll * Math.max(0, extent())
      scrollTo({top: target, behavior: 'instant'})
    }
  })
})()
