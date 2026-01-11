(() => {
  let overlayShown = false;
  let currentMessage = 'Loading...';
  const createOverlay = () => {
    if (document.getElementById('admin-loading-overlay')) return;
    const overlay = document.createElement('div');
    overlay.id = 'admin-loading-overlay';
    overlay.className = 'admin-loading-overlay';

    const center = document.createElement('div');
    center.className = 'admin-loading-center';

    const spinner = document.createElement('div');
    spinner.className = 'admin-spinner';

    const text = document.createElement('div');
    text.className = 'admin-loading-text';
    text.id = 'admin-loading-text';
    text.textContent = currentMessage;

    center.appendChild(spinner);
    center.appendChild(text);
    overlay.appendChild(center);
    document.body.appendChild(overlay);
  };

  const show = () => {
    const el = document.getElementById('admin-loading-overlay');
    if (el) el.classList.add('show');
    overlayShown = true;
  };

  const hide = () => {
    const el = document.getElementById('admin-loading-overlay');
    if (el) el.classList.remove('show');
    overlayShown = false;
  };

  const setMessage = (msg) => {
    const el = document.getElementById('admin-loading-text');
    currentMessage = msg;
    if (el) el.textContent = msg;
  };

  // Initialize once DOM is ready
  document.addEventListener('DOMContentLoaded', () => {
    createOverlay();
    // Hide when page finished loading
    window.addEventListener('load', hide, { once: true });

    // Show on navigation away (links, form submit)
    window.addEventListener('beforeunload', () => {
      // Do not overwrite message if overlay already shown (e.g., logging in/out)
      if (!overlayShown) {
        setMessage('Loading...');
      }
      show();
    });

    // Intercept form submissions to show spinner immediately
    document.addEventListener('submit', (e) => {
      const form = e.target;
      if (!(form instanceof HTMLFormElement)) return;
      // Custom message for admin login page
      const path = (location && location.pathname) || '';
      if (path.startsWith('/admin/login')) {
        setMessage('Logging In...');
      } else {
        setMessage('Logging Out...');
      }
      show();
    }, true);

    // Intercept anchor clicks that navigate
    document.addEventListener('click', (e) => {
      const target = e.target;
      if (!(target instanceof Element)) return;
      const anchor = target.closest('a');
      if (!anchor) return;
      const href = anchor.getAttribute('href');
      const targetAttr = anchor.getAttribute('target');
      const isJs = href && href.startsWith('javascript:');
      // Only show for real navigations in same tab
      if (!isJs && href && (!targetAttr || targetAttr === '_self')) {
        // Custom message for admin logout link
        if (href.includes('/admin/logout')) {
          setMessage('Logging Out...');
        } else {
          setMessage('Loading...');
        }
        show();
      }
    }, true);

    // Wrap fetch to show during network calls
    if (window.fetch) {
      const origFetch = window.fetch;
      window.fetch = (...args) => {
        // Determine URL of the request
        const req = args[0];
        const href = typeof req === 'string' ? req : (req && req.url) || '';
        const isLogout = href && href.includes('/admin/logout');
        if (isLogout) {
          setMessage('Logging out...');
        } else if (!currentMessage.startsWith('Logging ')) {
          // Keep existing message if already logging in/out
          setMessage('Loading...');
        }
        show();
        return origFetch(...args).finally(() => hide());
      };
    }

    // Wrap XMLHttpRequest
    const OrigXHR = window.XMLHttpRequest;
    function WrappedXHR() {
      const xhr = new OrigXHR();
      const open = xhr.open;
      xhr.open = function (...args) {
        // Capture URL for later detection
        xhr._admin_url = args && args[1] ? String(args[1]) : '';
        return open.apply(xhr, args);
      };
      const send = xhr.send;
      xhr.send = function (...args) {
        const isLogout = (xhr._admin_url || '').includes('/admin/logout');
        if (isLogout) {
          setMessage('Logging out...');
        } else if (!currentMessage.startsWith('Logging ')) {
          setMessage('Loading...');
        }
        show();
        xhr.addEventListener('loadend', hide, { once: true });
        return send.apply(xhr, args);
      };
      return xhr;
    }
    window.XMLHttpRequest = WrappedXHR;
  });
})();
