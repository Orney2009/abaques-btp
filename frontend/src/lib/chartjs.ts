import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend,
} from 'chart.js'
import annotationPlugin from 'chartjs-plugin-annotation'

// Enregistrement centralisé (une seule fois) pour les 2 abaques `interpolation`
// (DTS section 5.5 — rendu Chart.js limité à flambement EC3 et Terzaghi).
ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend, annotationPlugin)

export { Line } from 'vue-chartjs'
