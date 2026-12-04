(() => {
  'use strict'

  const getStoredTheme = () => localStorage.getItem('theme')
  const setStoredTheme = theme => localStorage.setItem('theme', theme)
  const colorSchemePreference = window.matchMedia('(prefers-color-scheme: dark)')

  const getPreferredTheme = () => getStoredTheme() || 'auto'

  const resolveTheme = theme => {
    if (theme === 'auto') {
      return colorSchemePreference.matches ? 'dark' : 'light'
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
    if (document.documentElement.getAttribute('data-bs-theme') !== resolvedTheme) {
      document.documentElement.setAttribute('data-bs-theme', resolvedTheme)
    }
    updateThemeToggle(resolvedTheme)
  }

  setTheme(getPreferredTheme())

  colorSchemePreference.addEventListener('change', () => {
    const storedTheme = getStoredTheme()
    if (!storedTheme || storedTheme === 'auto') {
      setTheme('auto')
    }
  })

  document.addEventListener('click', event => {
    const themeToggle = event.target instanceof Element ? event.target.closest('#theme-toggle') : null
    if (!themeToggle) {
      return
    }

    const currentTheme = document.documentElement.getAttribute('data-bs-theme')
    const nextTheme = currentTheme === 'dark' ? 'light' : 'dark'
    setStoredTheme(nextTheme)
    setTheme(nextTheme)
  })

  document.addEventListener('DOMContentLoaded', () => {
    updateThemeToggle(document.documentElement.getAttribute('data-bs-theme'))
  })
})()
