import { defineAsyncComponent } from 'vue';
import type { Theme } from 'vitepress';
import Layout from './Layout.vue';
import './styles/zfinder.css';

// Eagerly bundle lightweight above-the-fold homepage components
import GuangsuyunFixedPlans from './components/GuangsuyunFixedPlans.vue';
import CommercialBrandsGrid from './components/CommercialBrandsGrid.vue';
import ZFinderWorkbench from './components/ZFinderWorkbench.vue';

// Code-split heavy directory, chart, and calculator components
const ZCompareTool = defineAsyncComponent(() => import('./components/ZCompareTool.vue'));
const ZReceiptCalc = defineAsyncComponent(() => import('./components/ZReceiptCalc.vue'));
const BrandAtlasDirectory = defineAsyncComponent(() => import('./components/BrandAtlasDirectory.vue'));
const BrandDetailWidget = defineAsyncComponent(() => import('./components/BrandDetailWidget.vue'));
const ObservatoryReport = defineAsyncComponent(() => import('./components/ObservatoryReport.vue'));
const EvidenceCenter = defineAsyncComponent(() => import('./components/EvidenceCenter.vue'));
const ClientsDirectory = defineAsyncComponent(() => import('./components/ClientsDirectory.vue'));
const AiToolsDirectory = defineAsyncComponent(() => import('./components/AiToolsDirectory.vue'));
const FreeResourcesDirectory = defineAsyncComponent(() => import('./components/FreeResourcesDirectory.vue'));
const ShortDramaHub = defineAsyncComponent(() => import('./components/ShortDramaHub.vue'));
const ShortDramaCostCalc = defineAsyncComponent(() => import('./components/ShortDramaCostCalc.vue'));
const DiagnosticsTool = defineAsyncComponent(() => import('./components/DiagnosticsTool.vue'));
const PagefindSearch = defineAsyncComponent(() => import('./components/PagefindSearch.vue'));

export default {
  Layout,
  enhanceApp({ app }) {
    app.component('GuangsuyunFixedPlans', GuangsuyunFixedPlans);
    app.component('CommercialBrandsGrid', CommercialBrandsGrid);
    app.component('ZFinderWorkbench', ZFinderWorkbench);
    app.component('ZCompareTool', ZCompareTool);
    app.component('ZReceiptCalc', ZReceiptCalc);
    app.component('BrandAtlasDirectory', BrandAtlasDirectory);
    app.component('BrandDetailWidget', BrandDetailWidget);
    app.component('ObservatoryReport', ObservatoryReport);
    app.component('EvidenceCenter', EvidenceCenter);
    app.component('ClientsDirectory', ClientsDirectory);
    app.component('AiToolsDirectory', AiToolsDirectory);
    app.component('FreeResourcesDirectory', FreeResourcesDirectory);
    app.component('ShortDramaHub', ShortDramaHub);
    app.component('ShortDramaCostCalc', ShortDramaCostCalc);
    app.component('DiagnosticsTool', DiagnosticsTool);
    app.component('PagefindSearch', PagefindSearch);
  },
} satisfies Theme;
