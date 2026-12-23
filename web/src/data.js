import audit from '../../audit/engineering.json';
import preprocess from '../../preprocess_stats.json';
import diagnostics from '../../evaluation/report_diagnostics.json';

export { audit, preprocess, diagnostics };

export const labels = {
  entailment: 'Implication', neutral: 'Neutre', contradiction: 'Contradiction',
};

export const genres = {
  fiction: 'Fiction', government: 'Administration', slate: 'Presse Slate',
  telephone: 'Téléphone', travel: 'Guides de voyage', facetoface: 'Face à face',
  letters: 'Lettres', nineeleven: 'Rapport du 11-Septembre', oup: 'Ouvrages OUP', verbatim: 'Revue Verbatim',
};

export const notes = {
  typique_entailment: ['Un changement de statut', 'L’extrait situe les îles dans la France actuelle et les décrit comme d’anciennes colonies.'],
  typique_neutral: ['Une intention ajoutée', 'La question sur le rejet des règles ne précise ni combat ni seigneurs locaux.'],
  typique_contradiction: ['Monter ou descendre', 'La cathédrale est en haut. L’itinéraire vers le bas mène aux portes de la ville nouvelle.'],
  difficile_piege_lexical: ['Les mêmes mots, un autre sens', 'L’extrait dit que les hypothèses ont servi à produire les projections. La conclusion affirme qu’elles ont servi à les éliminer.'],
  difficile_oral_coreference: ['Ce que l’oral laisse ouvert', 'La personne précise à qui elle prête. Elle ne donne pas le montant total des prêts.'],
};

export const number = new Intl.NumberFormat('fr-FR');
export const score = new Intl.NumberFormat('fr-FR', { minimumFractionDigits: 3, maximumFractionDigits: 3 });
export const percent = new Intl.NumberFormat('fr-FR', { style: 'percent', maximumFractionDigits: 1 });
