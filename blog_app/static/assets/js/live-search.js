(() => {
  'use strict'

  document.querySelectorAll('[data-live-search]').forEach(form => {
    const input = form.querySelector('[data-search-input]')
    const results = form.querySelector('[data-search-results]')
    const suggestionsUrl = form.dataset.suggestionsUrl

    if (!input || !results || !suggestionsUrl) {
      return
    }

    let debounceTimer
    let activeRequest

    const showMessage = message => {
      const item = document.createElement('p')
      item.className = 'live-search-message'
      item.textContent = message
      results.replaceChildren(item)
      results.hidden = false
    }

    const showResults = posts => {
      results.replaceChildren()

      if (posts.length === 0) {
        showMessage('No matching posts.')
        return
      }

      posts.forEach(post => {
        const link = document.createElement('a')
        link.className = 'live-search-result'
        link.href = post.url

        const title = document.createElement('span')
        title.className = 'live-search-result-title'
        title.textContent = post.title
        link.append(title)

        if (post.description) {
          const description = document.createElement('span')
          description.className = 'live-search-result-description'
          description.textContent = post.description
          link.append(description)
        }

        results.append(link)
      })

      results.hidden = false
    }

    input.addEventListener('input', () => {
      window.clearTimeout(debounceTimer)
      if (activeRequest) {
        activeRequest.abort()
        activeRequest = null
      }

      const query = input.value.trim()
      if (query.length < 2) {
        results.replaceChildren()
        results.hidden = true
        return
      }

      debounceTimer = window.setTimeout(async () => {
        const request = new AbortController()
        activeRequest = request
        showMessage('Searching...')

        try {
          const url = new URL(suggestionsUrl, window.location.href)
          url.searchParams.set('q', query)
          const response = await fetch(url, {
            headers: { Accept: 'application/json' },
            signal: request.signal,
          })

          if (!response.ok) {
            throw new Error(`Search request failed with status ${response.status}`)
          }

          const data = await response.json()
          if (activeRequest === request) {
            showResults(data.results)
          }
        } catch (error) {
          if (error.name === 'AbortError') {
            return
          }

          if (activeRequest === request) {
            showMessage('Search unavailable. Try submitting your search.')
          }
        } finally {
          if (activeRequest === request) {
            activeRequest = null
          }
        }
      }, 180)
    })

    input.addEventListener('keydown', event => {
      if (event.key === 'Escape') {
        results.hidden = true
      }
    })

    document.addEventListener('click', event => {
      if (!form.contains(event.target)) {
        results.hidden = true
      }
    })
  })
})()
