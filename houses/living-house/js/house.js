'use strict';
(() => {
    const $ = id => document.getElementById(id);
    let dna;
    const traits = [
        ['compactness', 'Компактность', 'От свободной композиции к плотному объёму'],
        ['complexity', 'Сложность', 'Больше помещений и связей между ними'],
        ['openness', 'Открытость', 'От камерных комнат к общим пространствам'],
        ['adaptability', 'Адаптивность', 'Потенциал будущих изменений структуры']
    ];
    const roomNames = ['Гостиная', 'Кухня и столовая', 'Спальня', 'Кабинет', 'Детская', 'Гостевая', 'Мастерская', 'Ванная', 'Техническая'];
    function render() {
        const embodied = dna.isEmbodied;
        const rs = embodied ? dna.regulatoryState : dna.activateRegulatoryLayer({});
        $('dna-id').textContent = dna.id;
        $('status').textContent = embodied ? '● Дом воплощён · судьба активна' : '● Пространство возможностей';
        $('embody').disabled = embodied;
        $('embody').innerHTML = embodied ? 'Дом воплощён <span>✓</span>' : 'Воплотить дом <span>↗</span>';
        traits.forEach(([key]) => {
            $(key).value = Math.round(dna.core[key] * 100);
            $(key).disabled = embodied;
            $('value-' + key).textContent = dna.core[key].toFixed(2);
        });
        $('plan-tag').textContent = embodied ? 'ВОПЛОЩЕНИЕ' : 'ПОТЕНЦИАЛ';
        $('plan-caption').textContent = embodied ? 'Выбранная организация пространства' : 'Один из возможных вариантов';
        $('plan').classList.toggle('preview', !embodied);
        $('plan').style.gap = `${Math.round(3 + (1 - dna.core.compactness) * 12)}px`;
        $('plan').innerHTML = Array.from({ length: rs.roomCount }, (_, i) => {
            const utility = i >= rs.roomCount - 2;
            const name = utility ? (i === rs.roomCount - 1 ? 'Техническая' : 'Ванная') : roomNames[i];
            return `<div class="room${utility ? ' utility' : ''}">${name}<span>${String(i + 1).padStart(2, '0')} / ${utility ? 'служебная зона' : 'жилое пространство'}</span></div>`;
        }).join('');
        $('metrics').innerHTML = [[rs.roomCount, 'помещений'], [rs.stairsCount, 'лестницы'], [rs.stairSteepness.toFixed(1) + '°', 'наклон лестниц']].map(([v, label]) => `<div class="metric"><b>${v}</b><span>${embodied ? label : label + ' · вариант'}</span></div>`).join('');
        const c = dna.core;
        $('modules').innerHTML = [
            ['↗', 'Лестницы', `Количество: ${c.stairs.countOptions.join(' / ')}`, `Наклон: ${c.stairs.steepnessRange.join('–')}°`, 'Дерево · бетон · металл'],
            ['▦', 'Планировка', `Комнаты: ${c.layout.roomCountRange.join('–')}`, `Связность: ${Math.round(c.layout.connectivity * 100)}%`, `Приоритет дневного света: ${Math.round(c.layout.naturalLightPriority * 100)}%`],
            ['⌂', 'Конструкция', `Большие пролёты: ${Math.round(c.structure.spanPreference * 100)}%`, 'Древесина · бетон · гибрид', `Потенциал адаптации: ${Math.round(c.adaptability * 100)}%`],
            ['☼', 'Инженерные системы', `Розетки на комнату: ${c.systems.electrical.outletsPerRoom} · ориентир`, `Естественный свет: ${Math.round(c.systems.lighting.naturalRatio * 100)}%`, `Пассивная вентиляция: ${Math.round(c.systems.ventilation.passivePriority * 100)}%`]
        ].map(([icon, title, ...lines]) => `<article class="module"><span class="icon">${icon}</span><h3>${title}</h3>${lines.map(line => `<p>${line}</p>`).join('')}</article>`).join('');
        const levels = { self: 'Самость', building: 'Дом', street: 'Улица', district: 'Район', city: 'Город', noosphere: 'Ноосфера' };
        $('hierarchy').innerHTML = Object.entries(dna.hierarchicalAwareness).map(([key, value]) => `<div class="level"><span>${levels[key]}</span><div class="track"><div style="width:${value * 100}%"></div></div><small>${Math.round(value * 100)}%</small></div>`).join('');
        $('event-count').textContent = `${dna.accumulatedExperience.length} СОБЫТИЙ`;
        $('experience').replaceChildren();
        if (!dna.accumulatedExperience.length) {
            $('experience').innerHTML = '<div class="empty"><b>◎</b>История ещё не началась.<br>Воплотите дом, чтобы активировать судьбу.</div>';
        } else {
            dna.accumulatedExperience.forEach(entry => {
                const node = document.createElement('article');
                node.className = 'event';
                const time = document.createElement('time');
                time.textContent = entry.time;
                const title = document.createElement('strong');
                title.textContent = entry.event === 'Embodiment' ? 'Воплощение дома' : entry.event;
                const note = document.createElement('p');
                note.textContent = entry.note;
                node.append(time, title, note);
                $('experience').append(node);
            });
        }
        window.housePreferences.apply();
    }
    $('traits').innerHTML = traits.map(([key, label, hint]) => `<div class="trait"><label for="${key}">${label}<output id="value-${key}" for="${key}"></output></label><p id="hint-${key}">${hint}</p><input type="range" id="${key}" min="0" max="100" step="1" aria-describedby="hint-${key}"></div>`).join('');
    traits.forEach(([key]) => $(key).addEventListener('input', event => {
        if (dna.isEmbodied) return;
        dna.core[key] = Number(event.target.value) / 100;
        render();
    }));
    $('embody').addEventListener('click', () => { dna.embody(); render(); });
    $('new').addEventListener('click', () => { dna = new CloudDNA(); render(); });
    dna = new CloudDNA();
    render();
})();
