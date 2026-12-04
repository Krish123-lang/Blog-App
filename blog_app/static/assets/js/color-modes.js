(() => {
  'use strict'

  const getStoredTheme = () => localStorage.getItem('theme')
  const setStoredTheme = theme => localStorage.setItem('theme', theme)

  const getPreferredTheme = () => getStoredTheme() || 'auto'

  const resolveTheme = theme => {
    if (theme === 'auto') {
      return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
    }

    return theme
  }

  const updateThemeToggle = theme => {
    const themeToggle = document.querySelector('#theme-toggle')
    if (!themeToggle) {
      return
    }

    const nextTheme = theme === 'dark' ? 'light' : 'dark'
    const icon = themeToggle.querySelector('use')
    if (icon) {
      icon.setAttribute('href', theme === 'dark' ? '#sun-fill' : '#moon-stars-fill')
    }

    themeToggle.setAttribute('aria-label', `Switch to ${nextTheme} mode`)
    themeToggle.setAttribute('aria-pressed', String(theme === 'dark'))
    themeToggle.title = `Switch to ${nextTheme} mode`
  }

  const setTheme = theme => {
    const resolvedTheme = resolveTheme(theme)
    document.documentElement.setAttribute('data-bs-theme', resolvedTheme)
    updateThemeToggle(resolvedTheme)
  }

  setTheme(getPreferredTheme())

  window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => {
    const storedTheme = getStoredTheme()
    if (!storedTheme || storedTheme === 'auto') {
      setTheme('auto')
    }
  })

  window.addEventListener('DOMContentLoaded', () => {
    setTheme(getPreferredTheme())

    const themeToggle = document.querySelector('#theme-toggle')
    if (!themeToggle) {
      return
    }

    themeToggle.addEventListener('click', () => {
      const currentTheme = resolveTheme(getPreferredTheme())
      setStoredTheme(currentTheme === 'dark' ? 'light' : 'dark')
      setTheme(getPreferredTheme())
    })
  })
})()
