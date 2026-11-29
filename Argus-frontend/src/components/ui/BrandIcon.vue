<script setup lang="ts">
import { computed } from 'vue'
import { Compass, BookOpenCheck, FlaskConical, Sparkles, FolderKanban, GraduationCap, Files, MessagesSquare, Users, Settings, ChartNoAxesCombined, ShieldCheck } from 'lucide-vue-next'
const props=withDefaults(defineProps<{name?:string;size?:number}>(),{name:'college',size:22})
const icons={college:Compass,learn:BookOpenCheck,practice:FlaskConical,opps:Sparkles,project:FolderKanban,experience:FolderKanban,career:GraduationCap,documents:Files,qa:MessagesSquare,intelligent:MessagesSquare,assistant:MessagesSquare,groups:Users,settings:Settings,'admin-users':ShieldCheck,'admin-metrics':ChartNoAxesCombined}
const icon=computed(()=>icons[props.name.replace('college-','') as keyof typeof icons]||Compass)
</script><template><component :is="icon" :size="size" :stroke-width="1.65" aria-hidden="true"/></template>