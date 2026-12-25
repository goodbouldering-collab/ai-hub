// All decisions are local. The result links to an existing course, never a copied checkout URL.
const goals = [
  ['start', '初めてAIを使う', '普段の仕事を一つ選び、何をAIに頼めるか'],
  ['promotion', 'SNSやブログからお客さまを増やす', '誰に何を伝え、どこから予約してもらうか'],
  ['office', '返信や記録にかかる時間を減らす', 'よくある質問や会話を、どう返信文や記録にするか'],
  ['site', 'ホームページや予約の流れを直す', '初めての人がどこで迷い、何があれば申し込めるか']
];
const outcomes = [
  ['plan', 'やることを一つに絞りたい', '最初に試すことを一つに絞りたいです。'],
  ['sample', '実際に使うものを一つ作りたい', '仕事で試せる見本を一つ作りたいです。'],
  ['repeat', '自分で繰り返せる手順が欲しい', '次から自分でできるように、手順を残したいです。'],
  ['team', '社内での進め方を決めたい', '担当や確認の手順を決めて、社内で使いたいです。']
];
const questions = [
  ['どんなことをしたいですか？', goals],
  ['何を持ち帰りたいですか？', outcomes],
  ['どんな進め方が合いそうですか？', [
    ['free', 'まず無料で相談したい'],
    ['practice', '自分で手を動かして学びたい'],
    ['private', 'マンツーマンで教わりたい'],
    ['support', '制作や継続の支援も相談したい']
  ]]
];
const courses = {
  free: ['contact', '無料の準備相談', '20分・無料', '無料相談の予約へ'],
  private: ['individual-consultation', 'AI個別相談', '120分・8,800円', '個別相談の内容・予約へ'],
  practice: ['ai-solopreneur', 'AIソロプレナー講習', '120分・少人数 5,500円／個別 8,800円', '講習の内容・日程相談へ'],
  team: ['business-consultation', 'AI事業導入相談', '初回30分・無料', '事業向けの相談内容・予約へ'],
  site: ['ai-app-site', 'AIアプリサイト制作', '制作は99,000円〜・事前相談は無料', '制作内容と料金を見る']
};

export function recommend(goal, outcome, method) {
  const subject = goals.find(([key]) => key === goal)[2];
  const takeAway = outcomes.find(([key]) => key === outcome)[2];
  let course = method;
  if (method === 'support') {
    if (outcome === 'team') course = 'team';
    else if (goal === 'site') course = 'site';
    else if (goal === 'start' || outcome === 'plan') course = 'free';
    else course = 'team';
  } else if (method === 'practice' && outcome === 'plan' && goal === 'start') {
    course = 'private';
  } else if (method === 'private' && outcome === 'sample' && goal !== 'start') {
    course = 'practice';
  }
  const [id, name, terms, label] = courses[course];
  const oneToOne = method === 'private' && course === 'practice';
  return { id, name,
    terms: oneToOne ? 'マンツーマン・120分・8,800円' : terms, label,
    request: subject + 'を相談したいです。' + takeAway };
}

function bindGuide(modal) {
  const body = modal.querySelector('.diagnose-body');
  const box = modal.querySelector('.diagnose-box');
  const answers = [];
  let opener;
  function render() {
    const step = answers.length;
    const back = '<button type="button" class="diag-back">一つ戻る</button>';
    if (step < questions.length) {
      const [title, choices] = questions[step];
      body.innerHTML = '<div class="diag-progress">質問 ' + (step + 1) + ' / ' + questions.length + '</div>' +
        '<h3 class="diag-q" tabindex="-1">' + title + '</h3><div class="diag-opts">' +
        choices.map(([key, text]) => '<button type="button" class="diag-opt" data-key="' + key + '">' + text + '</button>').join('') +
        '</div>' + (step ? back : '');
    } else {
      const r = recommend(...answers);
      body.innerHTML = '<div class="diag-result"><h3 class="diag-result-badge" tabindex="-1">' + r.name + '</h3>' +
        '<p class="diag-result-meta">' + r.terms + '</p><p class="diag-result-desc"><strong>相談するときの伝え方</strong><br>「' +
        r.request + '」</p>' +
        (r.id === 'contact' ? '<p class="diag-result-desc">無料の20分では、取り組むことと進め方を決めます。</p>' : '') +
        '<a class="btn btn-primary" data-close-diag href="#' + r.id + '">' + r.label + ' →</a>' +
        (r.id === 'contact' ? '' : '<a data-close-diag class="diag-free" href="#contact">まずは20分、無料で相談する</a>') +
        '<div>' + back + '<button type="button" class="diag-restart">最初から</button></div></div>';
    }
    box.scrollTop = 0;
    body.querySelector('h3').focus({preventScroll:true});
  }

  function close() {
    modal.classList.remove('open');
    if (opener) opener.focus({preventScroll:true});
  }
  document.querySelectorAll('.diagnose-open').forEach(trigger => {
    trigger.addEventListener('click', event => {
      event.preventDefault();
      opener = trigger;
      answers.length = 0;
      modal.classList.add('open');
      render();
    });
  });
  modal.addEventListener('click', event => {
    const target = event.target;
    if (target === modal || target.closest('.diagnose-close,[data-close-diag]')) return close();
    const option = target.closest('.diag-opt');
    if (option) answers.push(option.dataset.key);
    else if (target.closest('.diag-restart')) answers.length = 0;
    else if (target.closest('.diag-back')) answers.pop();
    else return;
    render();
  });
  modal.addEventListener('keydown', event => {
    if (event.key === 'Escape') return close();
    if (event.key !== 'Tab') return;
    const focusable = modal.querySelectorAll('button,a[href]');
    const first = focusable[0], last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });
}

if (typeof document !== 'undefined') bindGuide(document.getElementById('diagnoseModal'));
