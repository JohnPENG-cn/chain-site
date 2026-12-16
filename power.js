/* power.js — 功率半导体五页的图（数据 window.POWERM 由 power/build.py 写入）。 */
(function(){
var M=window.POWERM;if(!M||!window.echarts)return;
var charts=[];
function mk(id,opt){var el=document.getElementById(id);if(!el||el.closest('#ch-shadow'))return;var c=echarts.init(el,null,{renderer:'svg'});c.setOption(opt);charts.push(c);}
var sm=window.matchMedia&&window.matchMedia('(max-width:600px)').matches;
var base={tooltip:{trigger:'axis'},legend:{top:0},grid:{left:44,right:20,top:40,bottom:30}};
var yrs=Object.keys(M.wsts_discrete);
mk('c-ov',Object.assign({},base,{xAxis:{type:'category',data:yrs},yAxis:{type:'value',name:'亿美元'},
 series:[{name:'分立器件销售额',type:'bar',data:yrs.map(function(y){return +(M.wsts_discrete[y]).toFixed(0);}),
  itemStyle:{opacity:.85},markLine:{symbol:'none',data:[{xAxis:'2025'}],label:{formatter:'预测 →',position:'end'}}}]}));
var names={xev:'新能源车',ice:'燃油车',pv:'光伏',ess:'储能',ind:'工业',grid:'电网',dc:'数据中心',cons:'消费及其他'};
mk('c-dem',Object.assign({},base,{legend:{bottom:0,itemWidth:12,itemHeight:8,textStyle:{fontSize:sm?10:12}},grid:{left:44,right:20,top:16,bottom:sm?64:44},xAxis:{type:'category',data:M.years},yAxis:{type:'value',name:'亿美元'},
 series:M.down.map(function(r){return {name:names[r.k]||r.k,type:'bar',stack:'d',data:r.val};})}));
mk('c-bal',Object.assign({},base,{xAxis:{type:'category',data:M.years},yAxis:{type:'value',name:'亿美元',min:150},
 series:[{name:'硅基需求',type:'bar',data:M.years.map(function(y){return M.si[y].demand;})},
         {name:'满产可供',type:'bar',data:M.years.map(function(y){return M.si[y].full;})}]}));
var tor=M.tornado.slice().reverse();
mk('c-tor',{tooltip:{trigger:'axis'},grid:{left:sm?110:170,right:30,top:20,bottom:30},
 xAxis:{type:'value',name:'%',axisLabel:{formatter:function(v){return v+'%';}}},
 yAxis:{type:'category',data:tor.map(function(t){return sm?t.name.replace('2027 年',''):t.name;}),axisLabel:{fontSize:sm?10:12}},
 series:[{name:'低端',type:'bar',data:tor.map(function(t){return +(t.lo*100).toFixed(1);})},
         {name:'高端',type:'bar',data:tor.map(function(t){return +(t.hi*100).toFixed(1);}),markLine:{symbol:'none',data:[{xAxis:0}],label:{formatter:'供需相等'}}}],
 legend:{bottom:0,show:false}});
var t;window.addEventListener('resize',function(){clearTimeout(t);t=setTimeout(function(){charts.forEach(function(c){c.resize();});},120);});
document.addEventListener('toggle',function(){charts.forEach(function(c){c.resize();});},true);
})();
