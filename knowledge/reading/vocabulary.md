[← Reading](README.md)

# 阅读生词本

<div class="vocab-summary">
  <div><strong>__READING_COUNT__</strong><span>个单词与短语</span></div>
  <div><strong>__PAPER_COUNT__</strong><span>套阅读真题</span></div>
</div>

<div class="vocab-controls">
  <input id="vocab-search" type="search" placeholder="搜索单词或释义" aria-label="搜索单词或释义">
  <select id="vocab-status-filter" aria-label="按掌握程度筛选">
    <option value="all">全部掌握程度</option>
    <option>Unfamiliar</option><option>Learning</option><option>Usable</option><option>Mastered</option>
  </select>
  <select id="vocab-paper-filter" aria-label="按试卷筛选">
    <option value="">全部试卷</option>
    __PAPER_OPTIONS__
  </select>
  <button id="vocab-reset" class="md-button">重置筛选</button>
</div>

<div class="vocab-table-wrap">
<table id="vocab-table" data-storage-key="ielts-atlas-reading-mastery-v1">
<thead><tr><th>No.</th><th>Word / Phrase</th><th>Meaning</th><th>Mastery</th><th>试卷来源</th></tr></thead>
<tbody>
__READING_ROWS__
</tbody>
</table>
</div>
