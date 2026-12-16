// Coordinates in mm. Use the assembly pose of the actual motion model, with the
// shoulder at 45 degrees to the crank axis. Displacements are part-local.
const deck=['Water','Jaw','Mount-1','Mount-2']
const aft=['Body','Tail','Follower','Elbow']
const mounted=[...deck,...aft,'Shoulder']
const fish=i=>['Runner-'+i,'Guide-'+i,'Wake-'+i,'Minnow-'+i]
const firstFish=[...mounted,...fish(1)]
const loaded=[...firstFish,...fish(2),...fish(3)]
function separateFish(...ids){
 const move={},arrows=[]
 for(const i of ids){
   const [runner,guide,wake,minnow]=fish(i)
   Object.assign(move,{[runner]:-25,[guide]:-53,[wake]:16,[minnow]:31})
   arrows.push([minnow,0,0,49,39],[wake,0,0,32,20],[runner,0,0,-4,7],[guide,0,0,-27,-18])
 }
 return {move,arrows}
}
const locks=Array.from({length:6},(_,i)=>'Lock-'+(i+1))
const nested=['Lagoon',...loaded,'Crank','Guard']
const seated=[...nested,...locks]
const filled=[...seated,'Lifter','Shark','Hinge']
const whole=[...filled,'Reef']
const lift=(parts,h)=>Object.fromEntries(parts.map(n=>[n,h]))
const three=n=>[n+'-1',n+'-2',n+'-3']
const plate=n=>plates.find(p=>Object.hasOwn(p.parts,n)).number
const cover={show:whole,angle:248,dir:[-105,41]}
const steps=[
 {section:'Head',title:'Position the lower jaw',take:['Water','Jaw'],show:['Water','Jaw'],move:{Jaw:28},dir:[24,26],
 focus:[60,26,38,135],arrows:[['Jaw',61.26,17.61,46.1,18.1],['Jaw',57.93,33.26,46.1,18.1]],
 do:'Set Water foam side up. Find the pair of holes between the round shoulder socket and the three long fish slots. Place the lower jaw with the white lip toward the fish.',
 check:'Align both screw holes. Look through the small hole near the lip. It must go all the way through Water.'},
 {section:'Head',title:'Fasten from below',take:['Mount-1','Mount-2'],show:deck,move:lift(['Mount-1','Mount-2'],-26),dir:[-18,-39],
 focus:[60,25,4,106],arrows:[['Jaw',61.26,17.61,-5,10],['Jaw',57.93,33.26,-5,10]],
 do:'Hold the jaw in place. Start both short turquoise screws from underneath. Turn clockwise from the slot side. Use a 2.6 mm flat blade and light pressure for all slotted screws.',
 check:'Seat both heads inside the recesses. Stop at first contact. The jaw should sit flat and the round lifter hole should remain clear.'},
 {section:'Tail',title:'Fit the rear follower',take:['Tail','Follower'],show:['Tail','Follower'],move:{Follower:-21},dir:[-9,-19],
 arrows:[['Follower',-18,0,9.2,23.2]],
 do:'Use the 24.45 mm Follower from this set. Turn it into the small socket under the tail fin from below. Stop at the flared shoulder.',
 check:'About 19 mm of smooth shaft projects below the tail. The pin should stay fixed.'},
 {section:'Tail',title:'Overlap the tongue',take:['Body'],show:['Body','Tail','Follower'],move:{Tail:25,Follower:25},dir:[-8,27],
 arrows:[['Tail',0,0,48.2,22.7]],
 do:'Rest the tail on the thin tongue at the back of the body. Keep the fin up and let the long pin hang free below the work surface.',
 check:'Center the large tail hole directly above the smaller hole in the tongue.'},
 {section:'Tail',title:'Secure the tail',take:['Elbow'],show:aft,move:{Elbow:45},dir:[-8,15],
 arrows:[['Elbow',-22,0,49.5,34.7]],
 do:'Pass the longest slotted screw (Elbow) down through the tail. Turn clockwise into the body tongue. Stop as soon as the wide shaft rests on the tongue.',
 check:'Both tips point down. The tail should swing freely with about 1 mm of up-and-down play. Do not tighten to remove that play.'},
 {section:'Water wheel',title:'Thread both slots',hint:'Use the wheel with its lower jaw from step 2 and the tail assembly from step 5.',take:[],show:[...deck,...aft],move:lift(aft,40),dir:[-10,25],
 focus:[61,-21,40,123],arrows:[['Elbow',-22,0,44.5,18.1],['Follower',-18,0,44.55,18.1]],
 do:'Hold Water with the foam marks up and space below. Guide the tip of Elbow into the curved slot nearest the round shoulder hole. The rear follower goes in the farther slot.',
 check:'Both pins pass through. The large hole at the front of Body sits above the round socket.'},
 {section:'Water wheel',title:'Secure the shoulder',take:['Shoulder'],show:mounted,move:{Shoulder:44},dir:[14,24],
 focus:[62,-15,46,121],arrows:[['Shoulder',65,0,53.6,34.3]],
 do:'Pass the screw with the widest slotted cap (Shoulder) through Body. Turn it into Water until its wide shaft seats on the deck. Stop there.',
 check:'The cap should clear Body by about half a millimeter. Check both joints swivel freely with the pins hanging clear.'},
 {section:'School',title:'Mount the first minnow',take:['Runner-1','Wake-1','Minnow-1','Guide-1'],show:firstFish,
 fade:mounted,...separateFish(1),dir:[95,15],focus:[18,63,10,166],
 labels:[['Minnow',58,14],['Wake',35,-15],['Water wheel',13,14],['Runner',-11,-11],['Guide screw',-38,5]],
 inset:{title:'Tighten from below',dir:[78,-57],focus:[18,63,7,36],tighten:'Guide-1'},
 do:'Push the runner up through the slot nearest the shark. Seen from above, the tab points counterclockwise. Fit the wake over the tab, ripples up. Seat the fish with its nose pointing the same way.',
 check:'Hold the fish flat. Pass the screw through the runner and wake. Turn clockwise until the collar seats. About 4 mm should stick out. Slide the fish from end to end.'},
 {section:'School',title:'Finish the school',repeat:'×2',take:['Runner-2','Runner-3','Wake-2','Wake-3','Minnow-2','Minnow-3','Guide-2','Guide-3'],show:loaded,dir:[104,17],fade:firstFish,
 inset:{title:'Check from above',school:true,dir:[104,89.99],focus:[-15,58,19,106]},
 ...separateFish(2,3),focus:[-16,57,10,175],
 do:'Repeat step 8 in the next two slots, going counterclockwise. Use the middle fish from the print plate in the middle slot. All three noses point away from the shark.',
 check:'The middle fish sits toward the center of the wheel on its wake. The other two sit toward the rim. All three should slide freely without twisting.'},
 {section:'Base',title:'Find the five seats',take:['Lagoon'],show:['Lagoon'],dir:[-90,89.99],world:true,marks:true,
 do:'Lay Lagoon flat with the smaller gear pocket on your right. All five hanging pins ride in the same wavy groove. The smooth raised track just outside it is for the mouth.',
 check:'Aim the shoulder (S) 45° above the line to the small post. E and F mark the elbow and rear pin. Numbers mark the three fish pins.'},
 {section:'Base',title:'Lower the wheel',hint:'Use the loaded wheel from step 9 and the base from step 10.',take:[],show:['Lagoon',...loaded],move:lift(loaded,101),dir:[-82,27],world:true,
 arrows:[['Lagoon',0,0,109,27],['Lagoon',-80,0,109,15],['Lagoon',80,0,109,15]],
 do:'Keep the shoulder at 45°. Center Water on the large post. Lower it level, shifting the fish and swinging the tail gently until all five pins enter the groove.',
 check:'The wheel rests evenly on its rails. If it rocks, lift it straight up and realign the pins. Do not press it flat.'},
 {section:'Base',title:'Mesh the gears',take:['Crank'],show:['Lagoon',...loaded,'Crank'],move:{Crank:56},dir:[-62,37],world:true,
 focus:[114,0,51,204],arrows:[['Lagoon',138.28,0,64.6,17]],
 do:'Check the orange grip spins and stays captive. Set the gear over the small post with the crab facing up. Turn the small gear gently until its teeth mesh with Water.',
 check:'Both rows of teeth sit at the same height. Leave the upper head and lifter off.'},
 {section:'Base',title:'Close the guard',take:['Guard'],show:nested,move:{Guard:107},dir:[-96,26],world:true,
 arrows:[['Lagoon',-98,0,120.2,15.2],['Lagoon',56,-91,120.2,13.2],['Lagoon',191,0,120.2,15.2]],
 do:'Lower Guard over the crank, fish, jaw and tail with the arrows up. Nest the stepped edge on the base. Line up all six holes.',
 check:'The rim sits flush. No wake or fin is caught. The guard should sit level under its own weight. Never use the screws to draw it down.'},
 {section:'Guard',title:'Fasten the rim',take:locks,show:seated,move:lift(locks,66),world:true,dir:[-90,36],
 arrows:pads.map(([x,y])=>['Lagoon',x,y,66,17.3]),repeat:'×6',sectionView:true,
 do:'Start each starfish screw by hand. Turn it back until you feel the thread drop in, then turn clockwise. Leave all six loose at first.',
 check:'Tighten opposite pairs with fingertips until the heads just touch. If a screw binds, back it out and start again. No tools.'},
 {section:'Mouth',title:'Drop in the lifter',take:['Lifter'],show:[...seated,'Lifter'],move:{Lifter:36},dir:[-8,35],
 focus:[62,35,37,93],arrows:[['Lifter',61.3,46.2,39.65,23.4]],
 do:'Remove the brim from the small flat end. Drop the rounded end through the hole near the lip. The dome rides on the ramp. The small flat end faces up.',
 check:'The lifter should slide freely. Keep the base level. The rod can fall out if you turn the base over.'},
 {section:'Mouth',title:'Nest the upper head',take:['Shark'],show:[...seated,'Lifter','Shark'],move:{Shark:28},dir:[24,23],
 focus:[60,29,47,113],arrows:[['Jaw',62,18,55,32]],
 do:'Keep the wheel at its assembly angle. Lower the upper head between the two cheeks. Point the teeth toward the white lip and let the head rest on the lifter.',
 check:'Look through the outer cheek. All three holes should line up. Keep the head steady.'},
 {section:'Mouth',title:'Secure the hinge',take:['Hinge'],show:filled,move:{Hinge:[36.19,7.69,0]},dir:[64,28],
 focus:[72,23,32,114],arrows:[['Jaw',92.1,24.8,29.9,73.3,20.8,29.9]],
 do:'Slide the small capped screw in from the outer cheek. Turn it gently into the far cheek until the smooth shoulder seats. Leave the upper head free to swing.',
 check:'Lift the nose slightly and let go. It should settle on the lifter under gravity. Stop if you feel any drag.'},
 {section:'Finish',title:'Twist on the reef',take:['Reef'],show:whole,move:{Reef:81},dir:[-103,32],world:true,
 arrows:[['Lagoon',0,0,99.8,26.8]],
 do:'Hold the sand rim and turn the island clockwise onto the center post. Stop at first contact. Keep fingers off the coral and leaves.',
 check:'Turn the crank clockwise twice. The reef stays still while the shark completes one lap, bites three times and wiggles six times.'},
 {section:'Service',title:'Remove the guard',hint:'Adult removal only. Stop turning before loosening screws. Leave the shark, fish and reef installed.',take:[],show:whole.filter(n=>!locks.includes(n)),move:{Guard:113},world:true,dir:[-85,27],service:true,
 arrows:[['Lagoon',-98,0,17,125],['Lagoon',56,-91,17,125],['Lagoon',191,0,17,125]],
 do:'Stop anywhere in the lap. Keep the base level. Turn all six starfish screws counterclockwise until free and set them aside.',
 check:'Lift straight up, keeping both ends level. Leave the gears still. To refit, lower the guard over the shark and crank and repeat step 14.'}
]
