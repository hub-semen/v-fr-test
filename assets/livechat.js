/* CS Live Chat: the Bitrix24 site button used on vodds.com (functions.php, ole777_chat_widget),
   switched to the French open line (voddscs-fr) instead of the button's default English one.
   Bitrix's own floating button is hidden; the chat is opened from the site's chat button
   through VoddsLiveChat.open(). The loader is fetched once the page has finished loading. */
(function () {
  var LOADER = 'https://hub.tri-7.com/upload/crm/site_button/loader_3_vasyc5.js';
  var TRIGGER = '.b24-widget-button-openline_livechat';
  var LINE = { code: 'blIfWFpQ', language: 'fr' };
  var loaded = false;

  function load() {
    if (loaded) return;
    loaded = true;
    var style = document.createElement('style');
    // Phones get Bitrix's fullscreen layout (.bx-livechat-mobile); narrow desktop windows get the
    // fixed 340px popup, so stretch it between the header and the chat button instead.
    style.textContent = '.b24-widget-button-wrapper{display:none!important}' +
      '@media (max-width:640px){.bx-livechat-wrapper:not(.bx-livechat-mobile){' +
      'left:12px!important;right:12px!important;top:66px!important;bottom:140px!important;' +
      'width:auto!important;height:auto!important}}';
    document.head.appendChild(style);
    // The loader creates BX.LiveChatWidget with the English line on this event; this listener
    // runs first and makes the constructor use the French line.
    window.addEventListener('onBitrixLiveChatSourceLoaded', function () {
      var Widget = window.BX && window.BX.LiveChatWidget;
      if (!Widget || typeof Proxy === 'undefined') return;
      window.BX.LiveChatWidget = new Proxy(Widget, {
        construct: function (target, args) {
          args[0] = Object.assign({}, args[0], LINE);
          return Reflect.construct(target, args);
        }
      });
    });
    var script = document.createElement('script');
    script.async = true;
    script.src = LOADER + '?' + (Date.now() / 60000 | 0);
    document.head.appendChild(script);
  }

  function open() {
    load();
    var tries = 0;
    (function attempt() {
      // the widget's show handler calls BX.LiveChat, which arrives after the button markup
      var trigger = document.querySelector(TRIGGER);
      if (trigger && window.BX && window.BX.LiveChat) return trigger.click();
      if (++tries < 80) setTimeout(attempt, 250);
    })();
  }

  if (document.readyState === 'complete') load();
  else window.addEventListener('load', load);

  function isOpen() {
    return !!document.querySelector('.bx-livechat-wrapper.bx-livechat-show');
  }

  function close() {
    if (window.BX && window.BX.LiveChat) window.BX.LiveChat.closeLiveChat();
  }

  // Page CTAs marked data-open-livechat open the chat instead of following their fallback href
  document.addEventListener('click', function (e) {
    var link = e.target.closest && e.target.closest('[data-open-livechat]');
    if (!link) return;
    e.preventDefault();
    open();
  });

  window.VoddsLiveChat = { open: open, close: close, isOpen: isOpen };
})();
