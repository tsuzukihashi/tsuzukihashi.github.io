/**
 * アプリのページのカードを、Pinterest のように高さを詰めて並べる。
 * カードは作った順（DOM の順）に、いちばん低い列へ入れる。段の見出し（.ga-tier）は全部の列をまたぐ。
 * 列の数は CSS（.ga-grid の grid-template-columns）が決める。
 * 絞り込み・並び替え・スクショの読み込みで高さや順が変わったら、置き直す。
 */
(function () {
  'use strict';

  Array.prototype.forEach.call(document.querySelectorAll('.ga-grid'), function (grid) {
    var queued = false;

    function layout() {
      queued = false;
      var style = getComputedStyle(grid);
      var columns = style.gridTemplateColumns.split(' ').length;
      var gap = parseFloat(style.columnGap) || 0;

      // 先に全部の高さを読んでから、まとめて置く（読み書きを交互にすると 400 枚で固まる）
      var items = Array.prototype.filter.call(grid.children, function (el) { return el.offsetParent !== null; })
        .map(function (el) {
          var s = getComputedStyle(el);
          return {
            el: el,
            wide: el.classList.contains('ga-tier'),
            height: Math.ceil(el.offsetHeight + parseFloat(s.marginTop) + parseFloat(s.marginBottom))
          };
        });

      var bottoms = [];
      for (var i = 0; i < columns; i++) bottoms.push(0);

      items.forEach(function (item) {
        var col = item.wide
          ? bottoms.indexOf(Math.max.apply(null, bottoms))
          : bottoms.indexOf(Math.min.apply(null, bottoms));
        var top = bottoms[col];
        var span = item.height + gap;
        item.el.style.gridColumn = item.wide ? '1 / -1' : String(col + 1);
        item.el.style.gridRow = (top + 1) + ' / span ' + span;
        for (var c = 0; c < columns; c++) {
          if (item.wide || c === col) bottoms[c] = top + span;
        }
      });
    }

    function queue() {
      if (queued) return;
      queued = true;
      requestAnimationFrame(layout);
    }

    var sizes = new ResizeObserver(queue);

    function watch() {
      Array.prototype.forEach.call(grid.children, function (el) { sizes.observe(el); });
      queue();
    }

    grid.classList.add('ga-grid--masonry');
    sizes.observe(grid);
    // カードの追加・並び替え（childList）と、絞り込みの .hidden の付け外し（class）
    new MutationObserver(watch).observe(grid, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
    watch();
  });
})();
