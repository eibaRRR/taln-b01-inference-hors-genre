import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { LazyMotion, MotionConfig, domAnimation, useReducedMotion } from 'motion/react';
import * as m from 'motion/react-m';
import { ArrowDownToLine, ChevronDown, ChevronLeft, ChevronRight, CircleHelp, GitCompare, Menu, X } from 'lucide-react';
import '@fontsource-variable/space-grotesk';
import '@fontsource-variable/source-sans-3';
import '@fontsource/ibm-plex-mono/400.css';
import './styles.css';
import { audit, preprocess, diagnostics, genres, notes } from './data.js';
import results from '../../evaluation/results.json';
import reportUrl from '../../RAPPORT.pdf?url';

const modelKeys = ['linear', 'alignment'];
const modelNames = { linear: 'TF-IDF + logistique', alignment: 'Alignement neuronal' };
const labelNames = ['Implication', 'Neutre', 'Contradiction'];
const splits = [['validation_matched', 'Matched'], ['validation_mismatched', 'Mismatched']];
const pages = [['comparatif', 'Comparatif'], ['cas', 'Cas annotés'], ['rejet', 'Seuil de rejet'], ['protocole', 'Protocole'], ['audit', 'Audit des données']];
const paper = 'https://aclanthology.org/N18-1101/';
const dataset = 'https://huggingface.co/datasets/nyu-mll/multi_nli#licensing-information';
const integer = new Intl.NumberFormat('fr-FR');
const format = new Intl.NumberFormat('fr-FR', {minimumFractionDigits: 3, maximumFractionDigits: 3});
const percent = new Intl.NumberFormat('fr-FR', {style: 'percent', maximumFractionDigits: 1});
const f = n => format.format(n);
const pct = n => percent.format(n);
const count = n => integer.format(n);
const sign = n => (n >= 0 ? '+' : '−') + f(Math.abs(n));
const interval = a => '[' + a.map(f).join(' · ') + ']';
const currentPage = () => pages.find(([key]) => location.hash === '#' + key)?.[0] ?? 'comparatif';
const modelLetter = key => key === 'linear' ? 'A' : 'B';
const activeScore = (p, i) => p[i];
const explain = {
  '86825n': 'L’extrait lie les compétences au contexte culturel. Il ne dit rien sur la façon de les mesurer. Le modèle A conserve la classe neutre, tandis que B conclut à une implication.',
  '130002e': 'Les deux phrases nient que les partis éliminent complètement ces termes. La différence d’orthographe complique leur rapprochement. Le modèle B suit l’annotation d’implication.',
  '57775c': 'L’extrait présente les dictionnaires et leurs textes de couverture. Il ne garantit pas l’absence de fautes. Les deux modèles interprètent à tort la conclusion comme une contradiction.',
  contre_exemple: 'La classe de référence provient des annotations MultiNLI. Comparez les deux prédictions avec la formulation exacte de la conclusion.',
};

function Segments({ label, choices, selected, onSelect }) {
  return <div className="segments" role="group" aria-label={label}>{choices.map(([key, text]) =>
    <button key={key} type="button" aria-pressed={key === selected} onClick={() => onSelect(key)}>{text}</button>
  )}</div>;
}

function ModelName({id}) {
  return <span className={'model-name ' + id}><span className="model-letter">{modelLetter(id)}</span>{modelNames[id]}</span>;
}

function SplitSwitch({split, setSplit}) {
  return <Segments label="Partition de validation" choices={splits} selected={split} onSelect={setSplit}/>;
}

function Headline({kicker, title, text, children}) {
  return <header className="headline"><div><p className="eyebrow">{kicker}</p><h1>{title}</h1><p className="head-dek">{text}</p></div>{children}</header>;
}

function Label({id}) {
  return <span className={'nli-label label-' + id}>{labelNames[id]}</span>;
}

function DotPlot({section, split}) {
  const [dimension, setDimension] = useState('genres');
  const [active, setActive] = useState(null);
  const reduce = useReducedMotion();
  const overall = {n:section.n, models:Object.fromEntries(modelKeys.map(key => [key,section.models[key].macroF1])), intervals:section.intervals};
  const rows = dimension === 'genres' ? [['global',overall], ...Object.entries(section.genres)] : [['global',overall]];
  const current = rows.find(([key]) => key === active) ?? rows[0];
  const max = 1;
  const coord = x => Math.max(0, Math.min(x/max*100,100));
  return <section className="figure" aria-labelledby="genre-title">
    <header className="figure-head"><div><p className="eyebrow">Évaluation par domaine</p><h2 id="genre-title">Même corpus, deux lectures</h2></div>
      <Segments label="Niveau du graphique" selected={dimension} onSelect={v => {setDimension(v); setActive(null);}}
        choices={ [['genres','Par genre'],['global','Global']] } /></header>
    <div className="plot-legend">{modelKeys.map(id => <ModelName key={id} id={id}/>)}<span>Trait fin&nbsp;: IC à 95 %</span></div>
    <div className="dot-plot" key={split}>
      {rows.map(([id, row]) => <button key={id} className={'plot-row ' + (id === current[0] ? 'selected' : '')}
        type="button" aria-pressed={id===current[0]} onClick={() => setActive(id)}
        aria-label={(genres[id] ?? 'Ensemble') + ': ' + modelKeys.map(key => modelNames[key] + ' ' + f(row.models[key])).join(', ')}>
        <span className="plot-label">{genres[id] ?? 'Ensemble'}</span>
        <span className="plot-track" aria-hidden="true">
          {modelKeys.map(key => {const range = row.intervals.models[key]; return <m.span
            key={key} className={'plot-marker ' + key} initial={reduce ? false : {opacity:.2, x:-10}} animate={{opacity:1,x:0}} transition={{duration:reduce ? 0 : .22}}
            style={{left:coord(range[0])+'%', width:(coord(range[1])-coord(range[0]))+'%'}}>
              <i style={{left: (coord(row.models[key])-coord(range[0])) / Math.max(.001,coord(range[1])-coord(range[0])) * 100 + '%'}} /></m.span>;})}
        </span>
        <span className="plot-values"><span>{f(row.models.linear)}</span><span>{f(row.models.alignment)}</span></span>
      </button>)}
      <div className="axis-line" aria-hidden="true"><span/><div><span>0,0</span><span>0,25</span><span>0,50</span><span>0,75</span><span>1,0</span></div><span/></div>
    </div>
    <div className="plot-note" aria-live="polite"><strong>{genres[current[0]] ?? 'Ensemble'}</strong>
      <span>{count(current[1].n)} paires</span><span>Écart B − A <b>{sign(current[1].models.alignment-current[1].models.linear)}</b></span>
      {current[0] === 'global'
        ? <span>IC 95 % de l’écart <b>{interval(current[1].intervals.delta)}</b></span>
        : <span>IC 99,5 % de l’écart (Bonferroni, 10 genres) <b>{interval(diagnostics?.[split]?.genresBonferroni?.[current[0]]?.delta ?? current[1].intervals.delta)}</b></span>}</div>
  </section>;
}

function MetricsTable({section}) {
  const metrics = [
    ['Exactitude', r=>pct(r.accuracy)], ['F1 · Implication', r=>f(r.classF1[0])],
    ['F1 · Neutre', r=>f(r.classF1[1])], ['F1 · Contradiction', r=>f(r.classF1[2])],
    ['ECE après calibration ↓', r=>f(r.ece)], ['Perte logarithmique ↓', r=>f(r.nll)], ['Brier multiclasse ↓', r=>f(r.brier)],
    ['Aire risque-couverture ↓', r=>f(r.curve.aurc)], ['Macro-F1 · prémisses non vues au fit', r=>f(r.unseenF1)],
  ];
  return <div className="scroll-table"><table><thead><tr><th scope="col">Mesure</th>{modelKeys.map(key=><th scope="col" key={key}><ModelName id={key}/></th>)}</tr></thead>
    <tbody>{metrics.map(([name, show]) => <tr key={name}><th scope="row">{name}</th>{modelKeys.map(key => <td key={key}>{show(section.models[key])}</td>)}</tr>)}</tbody></table></div>;
}

function Overview({split,setSplit}) {
  const reduce = useReducedMotion();
  const section=results.splits[split];
  const alt=results.splits[split===splits[0][0] ? splits[1][0] : splits[0][0]];
  const delta=section.models.alignment.macroF1-section.models.linear.macroF1;
  return <>
    <div className="issue"><span>ÉTUDE / MULTINLI</span><span>B01 · GROUPE 2</span><span>EN → RELATION LOGIQUE</span></div>
    <section className="cover">
      <div className="cover-copy"><h1>Inférence<br/>hors genre<span>.</span></h1>
        <p>Une conclusion tient-elle encore quand le texte change de registre ? Deux modèles répondent sur les mêmes paires d’extraits.</p></div>
      <div className="scoreboard">
        <div className="score-head"><div><p className="eyebrow">MESURE PRINCIPALE</p><h2>Macro-F1</h2></div><SplitSwitch split={split} setSplit={setSplit}/></div>
        {modelKeys.map(key=><div className={'score-line '+key} key={key}><div><ModelName id={key}/><small>IC 95 % {interval(section.intervals.models[key])}</small></div>
          <m.strong key={split} initial={reduce ? false : {opacity:.65}} animate={{opacity:1}} transition={{duration:reduce ? 0 : .2}}>{f(section.models[key].macroF1)}</m.strong></div>)}
        <div className="score-foot"><span>{count(section.n)} paires évaluées</span><span>Écart B − A <strong>{sign(delta)}</strong></span></div>
      </div>
    </section>
    <div className="argument">
      <div><p className="eyebrow">DÉFINIR LE PROBLÈME</p><p><strong>Matched</strong> reprend les genres du train. <strong>Mismatched</strong> mesure le transfert vers cinq autres genres.</p></div>
      <div><p className="eyebrow">LIRE LES RÉSULTATS</p><p>Les deux modèles diffèrent sur <strong>{pct(section.disagreementRate)}</strong> des paires. Dans l’autre partition, le macro-F1 vaut <strong>{f(alt.models.linear.macroF1)}</strong> et <strong>{f(alt.models.alignment.macroF1)}</strong>.</p></div>
      <a href="#cas" className="document-link">Ouvrir les cas annotés <ChevronRight size={18}/></a>
    </div>
    <DotPlot section={section} split={split}/>
    <details className="sheet"><summary>Métriques complémentaires <ChevronDown size={18}/></summary><MetricsTable section={section}/></details>
  </>;
}

function TextRun({text, side, model, onToken}) {
  const parts=text.split(/(\s+)/);
  let index=0;
  return <p className="source-run" lang="en">{parts.map((word,i)=>{
    if (!word || /^\s+$/.test(word)) return word;
    const at=index++;
    const evidence=model.evidence.find(x=>x.side===side && x.index===at);
    return evidence ? <button key={i} className={'ink-token '+(evidence.delta >= 0 ? 'positive' : 'negative')}
      onClick={()=>onToken(evidence)} type="button" aria-label={word + ', retrait : ' + sign(-evidence.delta)}>{word}</button> : word;
  })}</p>;
}

function ProbabilityLines({probs}) {
  return <div className="probability-lines">{probs.map((value,i)=><div key={i}><span>{labelNames[i]}</span>
    <span className="prob-track" aria-hidden="true"><span style={{width:value*100+'%'}}/></span><strong>{pct(value)}</strong></div>)}</div>;
}

function CaseStudy() {
  const [scope,setScope]=useState('benchmark');
  const [idx,setIndex]=useState(0);
  const [key,setModel]=useState('alignment');
  const [token,setToken]=useState(null);
  const [version,setVersion]=useState(0);
  const reduce=useReducedMotion();
  const sample = scope === 'benchmark';
  const items=sample ? [...results.examples].sort((a,b)=>Number(a.tag==='contre_exemple')-Number(b.tag==='contre_exemple') || a.tag.localeCompare(b.tag))
    : results.controls.filter(x=>x.type===scope);
  const item=items[idx];
  const selected=sample ? item.models[key] : null;
  const title=sample ? (notes[item.tag]?.[0] ?? 'Cas ' + item.pairID) : item.id;
  const move=next=>{setIndex(Math.min(items.length-1,Math.max(0,next)));setToken(null);setVersion(0);};
  const gold=sample ? item.label : item.gold[version];
  const [premise,hypothesis]=sample ? [item.premise,item.hypothesis] : [item.first,item.second][version];
  return <><Headline kicker="LECTURE AU NIVEAU D’UNE PAIRE" title="Cas annotés" text="Relisez la prémisse, comparez les trois probabilités et observez ce qui bouge quand un mot ou la formulation change."/>
    <div className="case-tools"><Segments label="Série de cas" choices={ [['benchmark','MultiNLI'],['style','Style'],['quantity','Quantités']] } selected={scope}
      onSelect={v=>{setScope(v);setIndex(0);setToken(null);setVersion(0);}}/>
      <div className="pager"><button type="button" onClick={()=>move(idx-1)} disabled={!idx} aria-label="Cas précédent"><ChevronLeft size={20}/></button>
        <span>{idx+1} / {items.length}</span><button type="button" onClick={()=>move(idx+1)} disabled={idx+1===items.length} aria-label="Cas suivant"><ChevronRight size={20}/></button></div></div>
    <div className="dossier">
      <aside className="dossier-nav" aria-label="Choix du cas">{items.map((row,i)=><button key={row.id ?? row.split+row.row} type="button" aria-pressed={i===idx} onClick={()=>move(i)}>
        <span>{String(i+1).padStart(2,'0')}</span>{notes[row.tag]?.[0] ?? row.id ?? row.pairID}</button>)}</aside>
      <m.article className="paper" key={scope+idx} initial={reduce ? false : {opacity:0,y:4}} animate={{opacity:1,y:0}} transition={{duration:reduce ? 0 : .19}}>
        <div className="paper-heading"><div><p className="eyebrow">{sample ? (genres[item.genre] + ' / ' + item.pairID) : 'EXEMPLE CONSTRUIT'}</p><h2>{title}</h2></div><Label id={gold}/></div>
        {sample ? <Segments label="Surlignage par modèle" choices={modelKeys.map(k=>[k,modelLetter(k)+' · '+modelNames[k]])} selected={key} onSelect={v=>{setModel(v);setToken(null);}}/>
          : <Segments label="Formulation" choices={[[0,'Originale'],[1,'Transformée']]} selected={version} onSelect={setVersion}/>}
        <div className="passage"><h3>Prémisse</h3>{sample?<TextRun text={premise} side={0} model={selected} onToken={setToken}/>:<p lang="en">{premise}</p>}</div>
        <div className="passage"><h3>Hypothèse</h3>{sample?<TextRun text={hypothesis} side={1} model={selected} onToken={setToken}/>:<p lang="en">{hypothesis}</p>}</div>
        {sample && <div className="evidence" aria-live="polite"><CircleHelp size={17}/><span>{token
          ? <><b lang="en">{token.word}</b> · après retrait, la probabilité de la classe initialement prédite varie de <b>{sign(-token.delta)}</b>.</>
          : 'Sélectionnez un mot souligné pour voir l’effet de son retrait sur le score. Ce signal dépend du modèle et du contexte.'}</span></div>}
        {sample && <div className="editor-note"><b>Lecture de référence</b><p>{notes[item.tag]?.[1] ?? explain[item.pairID] ?? explain[item.tag]}</p></div>}
      </m.article>
      <aside className="model-reads" aria-label="Prédictions des modèles">{modelKeys.map(k=>{
        const probs=sample ? item.models[k].probabilities : item.models[k][version];
        const pred=sample ? item.models[k].prediction : probs.indexOf(Math.max(...probs));
        const rejected=sample ? item.models[k].rejected : activeScore(probs,pred)<results.models[k].threshold;
        return <section key={k} className={'model-read '+k}><ModelName id={k}/><div className="read-verdict"><Label id={pred}/>
          <span>{rejected?'À relire':'Acceptée au seuil'}</span></div>
          <ProbabilityLines probs={probs}/>
        </section>;})}</aside>
    </div>
    <p className="field-note">Prédictions calculées hors ligne. Les probabilités ont été ajustées sur une partition de calibration issue du train. Les variations de style et de quantité sondent des cas précis.</p>
  </>;
}

function RiskChart({section, active, model}) {
  const width=600, height=245, x0=49, y0=202;
  const x=t=>x0+t*524, y=t=>y0-t*170;
  return <svg className="risk-chart" viewBox={'0 0 '+width+' '+height} role="img" aria-label="Risque par couverture pour les deux modèles">
    {[0,.25,.5,.75,1].map(t=><g key={t}><path d={'M'+x0+' '+y(t)+'H'+x(1)} className="gridline"/>
      <text x="4" y={y(t)+4}>{Math.round(t*100)} %</text><text x={x(t)} y="224" textAnchor="middle">{Math.round(t*100)} %</text></g>)}
    {modelKeys.map(key=><polyline key={key} className={'risk-line '+key} points={section.models[key].curve.points.map(p=>x(p.coverage)+','+y(p.risk)).join(' ')}/>)}
    {active.risk!==null && <circle className={'risk-focus '+model} cx={x(active.coverage)} cy={y(active.risk)} r="6"/>}
  </svg>;
}

function Reliability({spec}) {
  const toPercent = n => pct(n);
  return <div>
    <p>ECE sur dix intervalles fixes : <strong>{f(spec.uncalibrated.ece)}</strong> avant calibration et <strong>{f(spec.ece)}</strong> après.
      Une confiance de 70 % correspond à une exactitude proche de 70 % lorsque les probabilités sont bien calibrées.</p>
    <div className="scroll-table"><table><thead><tr><th scope="col">Tranche du score maximal</th><th scope="col">Paires</th><th scope="col">Confiance moyenne</th><th scope="col">Exactitude</th></tr></thead>
      <tbody>{spec.bins.map(bin=><tr key={bin.from}><th scope="row">{toPercent(bin.from)} à {toPercent(bin.from+.1)}</th>
        <td>{count(bin.count)}</td><td>{toPercent(bin.confidence)}</td><td>{toPercent(bin.accuracy)}</td></tr>)}</tbody></table></div>
  </div>;
}

function Rejection({split,setSplit}) {
  const [model,setModel]=useState('alignment');
  const [step,setStep]=useState(null);
  const section=results.splits[split];
  const spec=section.models[model];
  const points=spec.curve.points;
  const point=step===null ? spec.rejection : points[step];
  const sliderStep=step ?? points.findIndex(v=>v.coverage>=spec.rejection.coverage);
  return <><Headline kicker="DÉCISION / ABSTENTION" title="Seuil de rejet" text="Une paire reste à relire lorsque la plus grande des trois probabilités est inférieure au seuil.">
    <SplitSwitch split={split} setSplit={v=>{setSplit(v);setStep(null);}}/></Headline>
    <section className="risk-layout">
      <div className="figure risk-figure"><header className="figure-head"><div><p className="eyebrow">Couverture et taux d’erreur</p>
        <h2>Combien de paires garder ?</h2></div></header>
        <div className="plot-legend">{modelKeys.map(id=><ModelName key={id} id={id}/>)}</div><RiskChart section={section} active={point} model={model}/>
        <p className="field-note">Couverture en abscisse, taux d’erreur des paires gardées en ordonnée. Les scores identiques sont conservés ensemble.</p>
      </div>
      <div className="decision"><p className="eyebrow">Sélecteur de seuil</p><Segments label="Modèle du seuil" choices={modelKeys.map(k=>[k,modelLetter(k)])}
        selected={model} onSelect={v=>{setModel(v);setStep(null);}}/>
        <label htmlFor="threshold">Seuil de probabilité <strong>{f(point.threshold)}</strong></label>
        <input id="threshold" type="range" min="0" max={points.length-1} value={Math.max(0,sliderStep)} onChange={e=>setStep(Number(e.target.value))}
          aria-valuetext={f(point.threshold)+' ; couverture '+pct(point.coverage)}/>
        <dl className="decision-result" aria-live="polite"><div><dt>Couverture</dt><dd>{pct(point.coverage)}</dd></div><div><dt>Risque</dt><dd>{point.risk===null?'—':pct(point.risk)}</dd></div>
          <div><dt>Paires gardées</dt><dd>{count(point.accepted)}</dd></div></dl>
        <button className="text-button" type="button" disabled={step===null} onClick={()=>setStep(null)}>Revenir au seuil de calibration</button>
        <p>{step===null?'Seuil fixé avec une cible de 80 % de couverture sur la calibration issue du train.':'Exploration de la validation, en dehors du réglage du seuil publié.'}</p>
      </div>
    </section>
    <details className="sheet"><summary>Évaluer la calibration des probabilités <ChevronDown size={18}/></summary><Reliability spec={spec}/></details>
    <details className="sheet"><summary>Voir la matrice de confusion <ChevronDown size={18}/></summary>
      <div className="scroll-table"><table><caption>{modelNames[model]} · vérité en ligne et prédiction en colonne · couverture totale</caption>
      <thead><tr><th scope="col">Classe</th>{labelNames.map(name=><th scope="col" key={name}>{name}</th>)}</tr></thead>
      <tbody>{spec.matrix.map((row,i)=><tr key={i}><th scope="row">{labelNames[i]}</th>{row.map((v,j)=><td className={i===j?'diag':''} key={j}>{count(v)}</td>)}</tr>)}</tbody></table></div>
    </details>
  </>;
}

function Protocol() {
  return <><Headline kicker="PROVENANCE / CONCEPTION" title="Protocole" text="Deux modèles de classification à trois classes, entraînés localement sur les mêmes exemples MultiNLI."/>
    <div className="negotiation">
      {modelKeys.map(key=><section key={key}><ModelName id={key}/><h2>{key==='linear'?'Mots, groupes de mots et recouvrement':'Aligner, comparer et agréger'}</h2>
        <p>{key==='linear'?'La régression logistique combine trois canaux TF-IDF : prémisse, hypothèse et termes partagés. Des signaux simples complètent ces représentations : longueur, négation, recouvrement numérique et similarité.'
        :'Le réseau apprend des représentations partagées du vocabulaire, les contextualise localement, puis aligne chaque phrase sur l’autre. La classification repose sur les comparaisons agrégées.'}</p></section>)}
    </div>
    <section className="sheet"><h2>Circulation des données</h2><ol className="method-stages">
      {[['fit','Entraînement'],['dev','Sélection de l’époque'],['cal','Calibration et seuil']].map(([key, text])=>
        <li key={key}><strong>{text}</strong><span>{count(results.partitions[key].n)} paires / {count(results.partitions[key].clusters)} prémisses</span></li>)}
      <li><strong>Évaluation figée</strong><span>{count(results.splits.validation_matched.n+results.splits.validation_mismatched.n)} paires de validation</span></li>
    </ol><p>La partition source train est séparée par hachage de prémisse normalisée. Les intervalles à 95 % reposent sur {count(results.bootstrapDraws)} rééchantillonnages appariés des prémisses, conditionnellement aux modèles entraînés.</p></section>
    <section className="sheet"><h2>Pourquoi ces choix ?</h2><p>La référence linéaire permet un entraînement CPU rapide. Le réseau d’alignement introduit une interaction entre les phrases et reste entraînable localement. Un modèle préentraîné sur MNLI aurait compliqué le contrôle de la provenance des données et la comparaison des conditions d’apprentissage.</p><p>L’évaluation comprend le test de sensibilité à des changements ciblés, les scores par genre et le transfert d’un seuil de calibration. Elle porte sur les validations publiques. Le test officiel reste distinct.</p></section>
  </>;
}

function DataAudit() {
  const [split,setSplit]=useState('validation_mismatched');
  const selected=audit.splits[split];
  const overlap=audit.crossSplit['train/'+split];
  return <><Headline kicker="QUALITÉ / TRAÇABILITÉ" title="Audit des données" text="Les résultats sont reliés aux lignes sources, aux sorties prétraitées et aux contrôles d’identité."/>
    <SplitSwitch split={split} setSplit={setSplit}/>
    <div className="audit-ledger">
      <div><strong>{count(selected.rows)}</strong><span>Paires dans la validation</span></div>
      <div><strong>{count(selected.pairIds.groups)}</strong><span>Identifiants répétés</span></div>
      <div><strong>{count(overlap.premisesNormalized)}</strong><span>Prémisses en commun avec le train source</span></div>
    </div>
    <section className="sheet"><h2>Les genres et leurs annotations</h2><div className="scroll-table"><table><thead><tr><th scope="col">Genre</th>
      {labelNames.map(name=><th scope="col" key={name}>{name}</th>)}</tr></thead><tbody>
      {Object.entries(selected.genres).map(([genre,counts])=><tr key={genre}><th scope="row">{genres[genre]}</th>{counts.map((value,i)=><td key={i}>{count(value)}</td>)}</tr>)}
    </tbody></table></div></section>
    <section className="sheet"><h2>Prétraitement avant inférence</h2><div className="scroll-table"><table><thead><tr><th scope="col">Variante</th><th scope="col">Paires modifiées</th><th scope="col">Mots avant</th><th scope="col">Mots après</th></tr></thead><tbody>
      {['v1_minimal','v2_agressif'].map((id,i)=>{const x=preprocess.variantes[id][split];return <tr key={id}><th scope="row">{i?'V2 · Agressif':'V1 · Minimal'}</th><td>{count(x.lignes_modifiees)}</td><td>{count(x.avant.mots)}</td><td>{count(x.apres.mots)}</td></tr>;})}
    </tbody></table></div><p>V1 est appliqué aux deux modèles. Les exportations de la séance ont été vérifiées ligne par ligne. Les résultats finaux utilisent la révision et l’indice de ligne comme clé.</p></section>
    {selected.idCollisionDetails.length>0 && <details className="sheet"><summary>Identifiants en collision <ChevronDown size={18}/></summary><div className="scroll-table"><table><thead><tr><th scope="col">pairID</th><th scope="col">Indices de source</th><th scope="col">Annotations</th></tr></thead><tbody>
      {selected.idCollisionDetails.map(v=><tr key={v.pairID}><th scope="row">{v.pairID}</th><td>{v.rows.join(', ')}</td><td>{v.labels.map(x=>labelNames[x]).join(', ')}</td></tr>)}
    </tbody></table></div></details>}
    <section className="sheet"><h2>Attribution</h2><p>MultiNLI · Adina Williams, Nikita Nangia et Samuel R. Bowman (2018). La fiche précise les conditions OANC et les licences propres aux sources de fiction.</p>
      <p>Révision <code>{results.revision}</code></p><div className="links"><a href={dataset}>Fiche et licences</a><a href={paper}>Article d’origine</a></div></section>
  </>;
}

function App() {
  const [page,setPage]=useState(currentPage);
  const [split,setSplit]=useState(splits[0][0]);
  const [menu,setMenu]=useState(false);
  const reduce=useReducedMotion();
  useEffect(()=>{
    const switchPage=()=>{
      setPage(currentPage());setMenu(false);
      if (pages.some(([id])=>'#'+id===location.hash)) {
        document.querySelector('main')?.focus({preventScroll:true});
        window.scrollTo({top:0,behavior:'instant'});
      }
    };
    addEventListener('hashchange',switchPage);
    return ()=>removeEventListener('hashchange',switchPage);
  },[]);
  const body={comparatif:<Overview split={split} setSplit={setSplit}/>,cas:<CaseStudy/>,rejet:<Rejection split={split} setSplit={setSplit}/>,protocole:<Protocol/>,audit:<DataAudit/>};
  return <MotionConfig reducedMotion="user"><LazyMotion features={domAnimation} strict>
    <a className="skip" href="#main-content" onClick={event=>{event.preventDefault();document.querySelector('main').focus();}}>Aller au contenu</a>
    <header className="mast"><div className="mast-inner">
      <a className="wordmark" href="#comparatif"><GitCompare size={26}/><span>MultiNLI<br/><small>ÉTUDE DE TRANSFERT</small></span></a>
      <button type="button" className="menu-toggle" aria-label={menu?'Fermer le menu':'Ouvrir le menu'} aria-controls="primary-nav" aria-expanded={menu} onClick={()=>setMenu(!menu)}>
        {menu?<X size={23}/>:<Menu size={23}/>}</button>
      <nav id="primary-nav" className={menu?'open':''} aria-label="Navigation principale">{pages.map(([id,name])=>
        <a href={'#'+id} aria-current={page===id?'page':undefined} key={id} onClick={()=>setMenu(false)}>{name}</a>)}</nav>
      <a href={reportUrl} className="report-link" download="RAPPORT.pdf"><ArrowDownToLine size={16}/> Rapport <span>PDF</span></a>
    </div></header>
    <main id="main-content" tabIndex="-1">
      <m.div key={page} initial={reduce ? false : {opacity:0,y:6}} animate={{opacity:1,y:0}} transition={{duration:reduce ? 0 : .24}}>
        {body[page]}
      </m.div>
      <footer className="site-footer"><strong>MultiNLI / B01</strong><span>Prédictions et statistiques calculées localement</span><a href={paper}>Williams et al. (2018)</a></footer>
    </main></LazyMotion></MotionConfig>;
}

createRoot(document.getElementById('root')).render(<App/>);
