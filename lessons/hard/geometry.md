# Geometry

[Hard problems](README.md)

## HG01

Let $H$ be the orthocenter of an acute scalene triangle $ABC$. Mark the three side midpoints, the three feet of the altitudes and the three midpoints of $AH,BH,CH$. Prove that the nine marks lie on one circle, and locate its center.

<details>
<summary>Hint 1</summary>

A dilation about $H$ already takes three points of the circumcircle to three of the marks.

</details>

<details>
<summary>Hint 2</summary>

Find the reflections of $H$ across $BC$ and across the midpoint of $BC$. Compare the second reflection with the antipode of $A$.

</details>

<details>
<summary>Solution</summary>

Write $O$ for the circumcenter. The dilation with center $H$ and ratio $1/2$ takes the circumcircle to a circle whose center is the midpoint of $HO$. It takes $A,B,C$ to the three marked midpoints on the altitudes.

Let $D$ be the foot from $A$ and reflect $H$ across $BC$ to $X$. In triangle $BHC$, the angles at $B$ and $C$ are $90^\circ-\angle ACB$ and $90^\circ-\angle ABC$. Thus $\angle BXC=\angle BHC=180^\circ-\angle BAC$. As $X$ and $A$ are on opposite sides of $BC$, $X$ lies on the circumcircle. Its image is $D$.

Let $Y$ be the antipode of $A$. Since $BY$ is perpendicular to $AB$ and $CY$ to $AC$, we have $BY\parallel CH$ and $CY\parallel BH$. The parallelogram $BHCY$ has diagonals $BC$ and $HY$ with the same midpoint. So the image of $Y$ is the midpoint of $BC$. Repeating both arguments for the other two sides accounts for all nine marks.

</details>

## HG02

Fix distinct points $B,C$ on a circle and let $A$ vary along one of the open arcs between them. Let $I$ be the incenter of $ABC$ and $J$ the intersection of the internal bisector at $A$ with the external bisector at $B$. Prove that the midpoint of $IJ$ is fixed, and determine the length $IJ$ using only the fixed circle and arc.

<details>
<summary>Hint 1</summary>

Extend $AI$ to its second meeting with the fixed circle.

</details>

<details>
<summary>Hint 2</summary>

Compare $\angle MBI$ and $\angle BIM$, where $M$ is that second meeting. Also find $\angle IBJ$.

</details>

<details>
<summary>Solution</summary>

The point $M$ where ray $AI$ meets the circle again is the midpoint of the arc $BC$ avoiding $A$, since the two angles at $A$ cut off equal arcs. This midpoint stays fixed. Write $\alpha=\angle BAC/2$ and $\beta=\angle ABC/2$.

The point $I$ lies between $A$ and $M$. Hence $\angle BIM=\alpha+\beta$ by the exterior angle theorem in $ABI$. Also $\angle MBC=\angle MAC=\alpha$. The rays $BM,BI$ lie on opposite sides of $BC$, so $\angle MBI=\alpha+\beta$. Thus $MI=MB$.

On the circle with center $M$ and radius $MB$, let $I'$ be opposite $I$. Since $B$ is off line $IM$, $\angle IBI'=90^\circ$. Therefore $BI'$ is the external angle bisector at $B$. As $I'$ also lies on $AI$, it is $J$. The required midpoint is $M$ and $IJ=2MB$.

</details>

## HG03

In a triangle $ABC$ take $D,E,F$ on the open sides $BC,CA,AB$ respectively. Under what necessary and sufficient condition on the six side pieces do the perpendiculars to those sides through $D,E,F$ pass through one point? Now decide whether, under this concurrency condition, the triangle can have $BD>DC$, $CE>EA$ and $AF>FB$ simultaneously.

<details>
<summary>Hint 1</summary>

An unknown common point introduces three distances to the vertices. Try to make their squares cancel.

</details>

<details>
<summary>Hint 2</summary>

For the converse, intersect two perpendiculars first. Compare the distances from this intersection to the endpoints of the remaining side.

</details>

<details>
<summary>Solution</summary>

The condition is $BD^2+CE^2+AF^2=DC^2+EA^2+FB^2$. If $P$ is the common point, Pythagoras gives $PB^2-PC^2=BD^2-DC^2$. Add the two analogous identities for $CA$ and $AB$. The left sides telescope, giving the condition.

Conversely, let $P$ be the intersection of the perpendiculars at $D,E$. These lines meet because $BC,CA$ are not parallel. The first two identities and the proposed condition give $PA^2-PB^2=AF^2-BF^2$. Let $T$ be the foot from $P$ to the full line $AB$. Then $AT^2-BT^2=AF^2-BF^2$ by Pythagoras. If $x$ is signed distance from $A$ along $AB$, the difference of squared distances to $A,B$ equals $x^2-(x-AB)^2=2x\cdot AB-AB^2$. It takes each value only once, so $T=F$.

All three strict inequalities would make the left side of our condition larger than the right. Hence they are incompatible with concurrence.

</details>

## HG04

Let $ABCDEFG$ be a regular heptagon in that order. Prove $\frac{1}{AB}=\frac{1}{AC}+\frac{1}{AD}$ without using trigonometry or quoting a cyclic quadrilateral product formula.

<details>
<summary>Hint 1</summary>

Clear the denominators. Can you place the three products among the sides and diagonals of a single quadrilateral?

</details>

<details>
<summary>Hint 2</summary>

Use $ABCE$. Choose $X$ on $AC$ so that $\angle ABX=\angle CBE$, and split the product $AC\cdot BE$ into two pieces.

</details>

<details>
<summary>Solution</summary>

Write $s=AB$, $u=AC$, $v=AD$. Equal arc lengths give $BC=s$, $CE=u$, $BE=AE=v$. We seek $uv=su+sv$.

The ray inside $\angle ABC$ with $\angle ABX=\angle CBE$ meets $AC$ at an interior point $X$ because $BE$ lies inside $\angle ABC$. The angles $\angle BAX$ and $\angle BEC$ subtend the same chord $BC$. Thus $ABX$ and $EBC$ are similar, giving $AX\cdot BE=AB\cdot CE$.

Subtracting the two equal angles at $B$ from $\angle ABC$ gives $\angle XBC=\angle ABE$. Also $\angle BCX=\angle BEA$ by chord $BA$. Hence $CBX$ and $EBA$ are similar, giving $CX\cdot BE=BC\cdot AE$. Adding gives $AC\cdot BE=AB\cdot CE+BC\cdot AE$, precisely the desired identity.

</details>

## HG05

Find all points $P$ in the plane of a rectangle $ABCD$ such that $PA+PC=PB+PD$. Next determine which nondegenerate parallelograms have a point $P$ for which both $PA+PC=PB+PD$ and $PA\cdot PC=PB\cdot PD$.

<details>
<summary>Hint 1</summary>

The two diagonals have the same midpoint. Express a sum of two squared distances using that midpoint.

</details>

<details>
<summary>Hint 2</summary>

Two numbers with a known sum and sum of squares have a known product. What does that tell you about the unordered pair?

</details>

<details>
<summary>Solution</summary>

For any parallelogram with diagonal midpoint $O$, the median identity gives $PA^2+PC^2=2PO^2+2OA^2$ and $PB^2+PD^2=2PO^2+2OB^2$. To see the first, project $P$ onto $AC$. In the two Pythagorean expansions the terms linear in the signed distance of the projection from $O$ cancel. The second follows the same way.

For a rectangle $OA=OB$. Equality of the two sums in the question now implies equality of the products by squaring. The pairs $PA,PC$ and $PB,PD$ are roots of the same monic quadratic with that sum and product, so they coincide up to order. In particular $PA=PB$ or $PA=PD$. Hence $P$ lies on the perpendicular bisector of $AB$ or of $AD$. Conversely reflection across either of those lines swaps the two diagonal pairs, so their distance sums agree.

For a general parallelogram, equality of both sums and products gives equality of the sums of squares and hence $OA=OB$. Its diagonals are equal. The opposite vertices now lie on a circle centered at $O$, and each angle subtends a diameter. Thus exactly the rectangles qualify.

</details>

## HG06

The incircle of triangle $ABC$ touches $BC,CA,AB$ at $D,E,F$. Prove that $AD,BE,CF$ meet at a point $P$. If $X,Y,Z$ are the feet from $P$ to $BC,CA,AB$, show that $PX\cdot BC\cdot AF=PY\cdot CA\cdot BD=PZ\cdot AB\cdot CE$.

<details>
<summary>Hint 1</summary>

Write $AF=AE=x$, $BD=BF=y$, $CE=CD=z$. Try expressing the areas of the three triangles around $P$ in terms of $x,y,z$.

</details>

<details>
<summary>Hint 2</summary>

Start with $P=AD\cap BE$. The triangles with bases $BD,DC$ have the same height both from $A$ and from $P$. Subtract areas.

</details>

<details>
<summary>Solution</summary>

The equal tangent lengths follow by congruence of the right triangles formed with the incenter. Use $x=AF=AE$, $y=BD=BF$, $z=CE=CD$. Take $P=AD\cap BE$, which is interior because the endpoints of the two segments alternate along the triangle boundary. Write $u,v,w$ for the areas of $PBC,PCA,PAB$ respectively.

The areas of $ABD,ACD$ are in ratio $y/z$, as are those of $PBD,PCD$. Subtracting the latter pair from the former gives $w/v=y/z$. The analogous subtraction at $E$ gives $u/w=z/x$. Thus $xu=yv=zw$.

If ray $CP$ meets $AB$ at $F'$, the same area subtraction there gives $AF'/F'B=v/u=x/y=AF/FB$. This forces $F'=F$. Finally $2u=PX\cdot BC$ and similarly for $v,w$, giving the three equal products.

</details>

## HG07

A point $P$ inside triangle $ABC$ satisfies $\angle APB=\angle BPC=\angle CPA=120^\circ$. Construct the equilateral triangle $ABD$ outside $ABC$. Prove that $PA+PB+PC=CD$ and that every other point $Q$ of the plane has $QA+QB+QC>CD$.

<details>
<summary>Hint 1</summary>

Rotate the entire plane by $60^\circ$ about $A$, taking $B$ to $D$.

</details>

<details>
<summary>Hint 2</summary>

If the image of $Q$ is $Q'$, compare the broken line $CQQ'D$ with $CD$. For uniqueness, compare line $CD$ and its inverse image under the rotation.

</details>

<details>
<summary>Solution</summary>

Assume $A,B,C$ are in counterclockwise order, reflecting the diagram if necessary. The rotation about $A$ taking $B$ to $D$ is clockwise through $60^\circ$. For any $Q$ its image $Q'$ satisfies $QQ'=QA$ and $Q'D=QB$, also when $Q=A$. The triangle inequality along $C,Q,Q',D$ gives the claimed lower bound.

For $P$ the rays $PA,PB,PC$ occur counterclockwise at intervals of $120^\circ$. In the equilateral triangle $APP'$, the ray $PP'$ lies $60^\circ$ counterclockwise from $PA$, so it is opposite $PC$. Also $\angle BPP'=60^\circ$. The image of ray $PB$ is ray $P'D$. Since $PB$ is $60^\circ$ counterclockwise from $PP'$, its clockwise rotation points in the direction from $P$ to $P'$. Thus $C,P,P',D$ lie in that order on a line. Equality follows.

Any equality point $Q$ must satisfy $Q,Q'\in CD$. Hence $Q$ lies on both line $CD$ and its inverse image under a $60^\circ$ rotation. These nonparallel lines already meet at $P$, so no other point works.

</details>

## HG08

Squares are drawn externally on the sides $AB,BC,CD,DA$ of a strictly convex quadrilateral in counterclockwise order. Their centers are $W,X,Y,Z$ respectively. Prove $WY=XZ$ and $WY\perp XZ$.

<details>
<summary>Hint 1</summary>

Use the midpoint of diagonal $AC$ to compare the two centers on either side of $B$.

</details>

<details>
<summary>Hint 2</summary>

Call the midpoint $M$. Compare triangles $WBM$ and $XBM$ indirectly by using the midpoint theorem on $ABC$. A quarter-turn about $M$ relates $W$ and $X$.

</details>

<details>
<summary>Solution</summary>

Let $M$ be the midpoint of $AC$ and $U,V$ the midpoints of $AB,BC$.

Walk from $W$ to $M$ via $U$, then from $M$ to $X$ via $V$. The step $WU$ is half of $AB$ turned counterclockwise by $90^\circ$. The step $MV$ is half of $AB$. Also $UM$ is half of $BC$, and $VX$ is half of $BC$ turned clockwise by $90^\circ$. Thus a clockwise quarter-turn of the entire first path, translated to start at $M$, ends at $X$. Equivalently a counterclockwise quarter-turn about $M$ sends $W$ to $X$.

On triangle $CDA$ the same argument sends $Y$ to $Z$ under that very rotation. It therefore takes $WY$ to $XZ$. If $W=Y$, the clockwise quarter-turn about that common square center would take $A$ to $B$ and $C$ to $D$. It would take the direction $AC$ to $BD$. This is impossible because $B$ lies on the right of directed line $AC$ and $D$ on the left, so $BD$ points toward the left side of $AC$. The segments are therefore nonzero, equal and perpendicular.

</details>

## HG09

Take a point $P$ off the three sidelines of a triangle $ABC$. Drop perpendiculars from $P$ to lines $BC,CA,AB$ at $X,Y,Z$ respectively. Prove that $X,Y,Z$ are collinear exactly when $P$ is on the circumcircle of $ABC$. The perpendiculars may land on extended sides.

<details>
<summary>Hint 1</summary>

Which four points lie on the circle with diameter $PC$? Find a second circle that also contains $P,Y$.

</details>

<details>
<summary>Hint 2</summary>

Use directed angles modulo $180^\circ$. At $Y$, compare the angles that $YX$ and $YZ$ make with $YP$.

</details>

<details>
<summary>Solution</summary>

First suppose none of the feet is a vertex. We use directed angles between lines modulo $180^\circ$, so reversing either line does not change the angle. The right angles at $X,Y$ put $P,X,C,Y$ on a circle. Likewise $P,Z,A,Y$ lie on a circle. Hence $\angle XYP=\angle XCP=\angle BCP$ and $\angle ZYP=\angle ZAP=\angle BAP$. The two angles on the left agree exactly when $X,Y,Z$ are collinear. The two on the right agree exactly when $A,B,C,P$ are concyclic, by the angle criterion for a circle.

The same equalities apply if a foot is a vertex, with one adjustment. If $X=C$, for example, then $\angle XYP$ is a right angle since $YC$ is perpendicular to $YP$, and $\angle BCP$ is also right since $PC$ is perpendicular to $BC$. If $Y=C$, then $YX=CX$ lies on $BC$ and $YP=CP$, giving $\angle XYP=\angle BCP$ directly. The cases $Z=A$ and $Y=A$ follow by the same two arguments with $A$ replacing $C$ and $Z$ replacing $X$. The coincidences $X=B$ or $Z=B$ do not collapse either circle. No two feet can agree, since a line through $P$ cannot be perpendicular to two intersecting sidelines.

</details>

## HG10

In an acute triangle $ABC$, choose $X,Y,Z$ in the open sides $BC,CA,AB$ respectively. Prove that the perimeter of $XYZ$ has a unique minimum. Determine the minimizing points.

<details>
<summary>Hint 1</summary>

Hold $X$ fixed and reflect it across the two sides through $A$.

</details>

<details>
<summary>Hint 2</summary>

The distance between the two reflected points is proportional to $AX$. To prove attainability, look for equal angles at the feet of two altitudes.

</details>

<details>
<summary>Solution</summary>

Let $U,V$ be the reflections of $X$ in $AB,AC$ respectively. Then the perimeter is $UZ+ZY+YV\ge UV$. The rays $AU,AV$ are separated by $2\angle BAC$, and $AU=AV=AX$. All such triangles $AUV$ are similar, so $UV$ is a fixed positive multiple of $AX$. Its minimum occurs only when $X=D$, the foot of the altitude from $A$.

Let $E,F$ be the feet from $B,C$ respectively. Acuteness places all three feet inside their sides. The circles with diameters $BC$ and $AC$ contain $E,F$ and $D,F$ respectively. Opposite angles of the resulting cyclic quadrilaterals give $\angle AFE=\angle BCE=\angle BCA$ and $\angle BFD=\angle ACD=\angle BCA$.

When $X=D$, reflecting $FD$ across $AB$ therefore makes $FU$ the ray opposite $FE$. Interchanging $B,C$ in the same argument gives $EV$ opposite $EF$. Thus the straight segment $UV$ passes through $F,E$ in that order and the lower bound is attained.

Equality requires $X=D$ and the broken path to follow this same straight segment. Its intersections with $AB,AC$ are unique, forcing $Z=F$ and $Y=E$.

</details>

## HG11

Let $I,O$ be the incenter and circumcenter of a triangle $ABC$, and let $r,R$ be the corresponding radii. A circle centered at $I$ has radius $\sqrt{2Rr}$. Determine, using only $R,r$, when two distinct tangents to this new circle can be drawn from $O$. Find their lengths when they exist. Derive any identity involving $OI$ that you use.

<details>
<summary>Hint 1</summary>

Use the two intersections of line $AI$ with the circumcircle to evaluate $R^2-OI^2$.

</details>

<details>
<summary>Hint 2</summary>

Let $M$ be the second intersection of ray $AI$ with the circumcircle and $N$ the antipode of $M$. Compare a right triangle at an incircle contact point with $MBN$.

</details>

<details>
<summary>Solution</summary>

Let $M$ be the second intersection of ray $AI$ with the circumcircle. Because the angle bisector cuts off equal arcs, $M$ is the midpoint of the arc $BC$ avoiding $A$. By the exterior angle theorem $\angle BIM=(\angle BAC+\angle ABC)/2$. Also $\angle MBI=\angle MBC+\angle CBI=(\angle BAC+\angle ABC)/2$ by the inscribed angle theorem. Thus $IM=BM$.

Let $N$ be opposite $M$ on the circumcircle and let $F$ be the incircle contact on $AB$. The arc $MB$ avoiding $A$ has measure $\angle BAC<180^\circ$, so $N$ is on the same side of $MB$ as $A$. The right triangles $AIF$ and $NMB$ have equal acute angles at $A,N$ since $\angle MNB=\angle MAB$. Hence $r/AI=BM/(2R)$, or $AI\cdot IM=2Rr$.

Intersecting chords through $I$, one a diameter, give $AI\cdot IM=(R-OI)(R+OI)$. Consequently $OI^2=R^2-2Rr$. Two tangents exist precisely when $OI^2>2Rr$, or $R>4r$. For each contact point $T$, the right triangle $OIT$ gives $OT^2=R^2-4Rr$.

</details>

## HG12

A strictly convex quadrilateral $ABCD$ has a circle tangent to all four sides, with center $I$. Its diagonals have distinct midpoints $M,N$. Prove that $M,I,N$ are collinear.

<details>
<summary>Hint 1</summary>

The equal tangent lengths at the vertices imply a relation among the four side lengths. Translate it into an area relation involving $I$.

</details>

<details>
<summary>Hint 2</summary>

For a variable point $P$, take the alternating sum of the signed areas of $PAB,PBC,PCD,PDA$. Check it at both diagonal midpoints.

</details>

<details>
<summary>Solution</summary>

Assume the vertices are counterclockwise. Write $[PAB]$ for signed area, positive on the left of line $AB$. Set $f(P)=[PAB]-[PBC]+[PCD]-[PDA]$. Each term is half a fixed base length times signed distance to a fixed line. Signed distance varies linearly along any straight path, since it is a perpendicular projection with a fixed origin. Thus $f$ is an affine function of $P$.

The tangent lengths from each vertex agree, so $AB+CD=BC+DA$. All four distances from $I$ to the sides are the radius. Hence $f(I)=0$.

At the midpoint of $AC$, the first two areas cancel because they use equal bases on $AC$ and have the same height from $B$. The other two cancel for the same reason with $D$. At the midpoint of $BD$, the first and last areas agree, as do the middle two. Therefore $f(M)=f(N)=0$.

Finally $f(A)=[ACD]-[ABC]$ and $f(C)=[CAB]-[CDA]$. If $f$ vanished everywhere, diagonal $AC$ would split the quadrilateral into equal areas. Then $B,D$ would have equal distances to $AC$ on opposite sides, so $AC$ would bisect $BD$. Applying the same argument at $B$ would show that $BD$ bisects $AC$, contradicting $M\ne N$. A nonzero affine function vanishing at two distinct points has exactly their line as its zero set. Thus $I$ lies on $MN$.

</details>

## HG13

In triangle $ABC$ take $D,E,F$ on the open sides $BC,CA,AB$. The circles through $A,E,F$ and $B,F,D$ intersect again at a point $P$ strictly inside $ABC$. Prove that $P$ also lies on the circumcircle of $CDE$. If the three circumcenters $U,V,W$ of $AEF,BFD,CDE$ are noncollinear, prove that $UVW$ is directly similar to $ABC$ in this order.

<details>
<summary>Hint 1</summary>

Compute the angle from $PD$ to $PE$ by going through $PF$. Work with directed angles modulo $180^\circ$.

</details>

<details>
<summary>Hint 2</summary>

The segment between two circumcenters is perpendicular to their common chord. Compare the angle between two such chords to an angle of $ABC$.

</details>

<details>
<summary>Solution</summary>

Use directed angles of lines modulo $180^\circ$. By the two circles, $\angle DPF=\angle DBF$ and $\angle FPE=\angle FAE$. Adding gives $\angle DPE=\angle DBF+\angle FAE=\angle DCE$, since $BF$ and $AF$ lie on the same line, as do $BD,CD$ and $AE,CE$. This is the angle criterion for $C,D,P,E$ to lie on one circle.

The common chords $PF,PD,PE$ are perpendicular to $UV,VW,WU$ respectively. Thus $\angle VUW=\angle FPE=\angle FAE=\angle BAC$. Likewise $\angle UVW=\angle FPD=\angle FBD=\angle ABC$. The centers are noncollinear since $\angle BAC$ is nonzero modulo $180^\circ$. If the triangles had opposite orientations, the directed equalities would make each of the first two interior angles supplementary to its partner. The four angles would sum to $360^\circ$, impossible since two angles in each triangle sum to less than $180^\circ$. Thus the orientations agree and the triangles are directly similar.

</details>

## HG14

Points $D,E,F$ on the sides $BC,CA,AB$ of a triangle satisfy $BD=BC/3$, $CE=CA/3$ and $AF=AB/3$. Lines $BE,CF$ meet at $P$, lines $CF,AD$ at $Q$, and lines $AD,BE$ at $R$. Prove that triangle $PQR$ has exactly one seventh of the area of $ABC$.

<details>
<summary>Hint 1</summary>

Locate $P$ on $CF$ by first finding the ratios of the three areas $PBC,PCA,PAB$.

</details>

<details>
<summary>Hint 2</summary>

Locate $Q$ and $R$ by cycling the letters. Compare $PQR$ with $CQD$ before comparing either with the entire triangle.

</details>

<details>
<summary>Solution</summary>

Use brackets for ordinary areas. Put $u=[PBC]$, $v=[PCA]$, $w=[PAB]$. Because $P$ lies on $BE$, subtracting the areas $PEC,PEA$ from $BEC,BEA$ gives $u/w=CE/EA=1/2$. Likewise $P$ lies on $CF$, so $v/u=AF/FB=1/2$. Hence $u:v:w=2:1:4$.

Along $CF$ the altitude above $AB$ decreases linearly to zero. Thus $PF/CF=w/[ABC]=4/7$, or $CP/CF=3/7$. Cycling the letters gives $AQ/AD=BR/BE=3/7$.

For $Q$ the same cycling gives $[QBC]:[QCA]:[QAB]=4:2:1$. Hence $QF/CF=1/7$. Similarly $RD/AD=1/7$. Consequently $P$ lies on $CQ$ with $QP/QC=1/2$, while $R$ lies on $QD$ with $QR/QD=3/4$.

Triangle $PQR$ therefore has $3/8$ of the area of $CQD$, since its two side lengths at $Q$ scale by those factors. Also $[CQD]/[CAD]=QD/AD=4/7$ and $[CAD]/[ABC]=CD/CB=2/3$. Multiplying gives $1/7$.

</details>

## HG15

Points $P,Q$ lie inside triangle $ABC$. At each vertex, the line to $P$ reflects in the internal angle bisector to the line to $Q$. Prove that the six perpendicular feet of $P,Q$ on the three sidelines lie on a single circle. Give a construction of its center.

<details>
<summary>Hint 1</summary>

Reflect $P$ across the two sidelines through $A$. Relate the two distances of the reflected points from $Q$.

</details>

<details>
<summary>Hint 2</summary>

If $P'$ is a reflection of $P$ through a sideline, the foot from $P$ is the midpoint of $PP'$. Compare it with the midpoint of $PQ$.

</details>

<details>
<summary>Solution</summary>

Reflect $P$ across $AB,AC$ to $U,V$. They are equidistant from $A$. We claim that reflection across line $AQ$ exchanges them.

Indeed, measuring directions from $AB$ toward $AC$, write $\theta=\angle BAC$ and $p=\angle BAP$. The directions of $AU,AV$ are $-p$ and $2\theta-p$. Their average is $\theta-p$, the given direction of $AQ$. Thus $QU=QV$. This argument remains valid when $P=Q$.

Let $M$ be the midpoint of $PQ$. The foot of $P$ on $AB$ is the midpoint of $PU$, so its distance to $M$ equals $QU/2$ by the midpoint identity. The foot on $AC$ similarly has distance $QV/2$. Repeating at $B$ shows that the three feet of $P$ lie at one distance from $M$.

For a given sideline the midpoint of the two feet is the perpendicular projection of $M$ onto that line. Hence both feet are equally far from $M$. This proves the result, including coincident feet. The common radius is positive since the three sidelines do not pass through one point.

</details>

## HG16

The tangents at $B,C$ to the circumcircle of triangle $ABC$ meet at $T$. Assume $A$ lies on the major arc $BC$ and that $AT$ meets the open segment $BC$ at $D$. Prove $BD/DC=AB^2/AC^2$. Then find the unique point of $BC$ whose distances to the lines $AB$ and $AC$ are in the ratio $AB:AC$.

<details>
<summary>Hint 1</summary>

Call the second intersection of $AT$ with the circumcircle $E$. Use two triangle similarities involving a tangent.

</details>

<details>
<summary>Hint 2</summary>

Derive $BE/CE=AB/AC$. Next look for two similar pairs of triangles formed by the intersecting chords $AE$ and $BC$.

</details>

<details>
<summary>Solution</summary>

Let $E$ be the other intersection of $AT$ with the circumcircle. The order on the secant is $T,E,D,A$, since $T$ is exterior and $D$ interior. The tangent and secant identity gives $TB^2=TE\cdot TA=TC^2$. The triangles $TBE$ and $TAB$ share their angle at $T$ and have proportional adjacent sides, so $BE/AB=TB/TA$. Likewise $CE/AC=TC/TA$. Thus $BE/CE=AB/AC$.

The angles at $D$ are vertically opposite, and $\angle BAD=\angle ECD$ by chord $BE$. Therefore $ABD$ and $CED$ are similar, giving $BD/ED=AB/CE$. Similarly $CD/ED=AC/BE$. Division gives $BD/DC=(AB/AC)(BE/CE)=AB^2/AC^2$.

For an interior point $X$ of $BC$, let $u,v$ be its distances from $AB,AC$. Comparing areas of $ABX$ and $ACX$ gives $BX/XC=AB\cdot u/(AC\cdot v)$. Hence $u/v=AB/AC$ exactly when $BX/XC=AB^2/AC^2$. There is only one such point, namely $D$. Neither endpoint has the required ratio.

</details>

## HG17

In a circle with chord $AB$, let $M$ be its midpoint. Two other distinct chords $CD,EF$ pass through $M$. Lines $CF$ and $DE$ meet the open segment $AB$ at distinct points $X,Y$ respectively. Prove that $M$ is the midpoint of $XY$.

<details>
<summary>Hint 1</summary>

Compare the powers of $X,Y$ with respect to the circle. Express each using its distance to $M$.

</details>

<details>
<summary>Hint 2</summary>

Drop perpendiculars from both $X$ and $Y$ to both $CD$ and $EF$. Compare the heights in two different ways. The equal angles you need stand on chords $DF$ and $CE$.

</details>

<details>
<summary>Solution</summary>

Write $h_X,k_X$ for the distances from $X$ to $CD,EF$ respectively and use similar notation at $Y$. Neither $X$ nor $Y$ equals $M$, since a line joining endpoints of the two distinct chords cannot pass through their intersection. Thus $h_X/h_Y=k_X/k_Y=MX/MY$ by similarity of the right triangles, with the same conclusion if a line is perpendicular to $AB$.

Now $h_X/k_Y=XC/YE$. Indeed, line $CF$ makes the same acute or right angle with $CD$ as line $ED$ makes with $EF$, since the inscribed angles at $C,E$ stand on chord $DF$. Compare the two right triangles with hypotenuses $XC,YE$, or use the lengths directly in the right-angle case. Likewise chord $CE$ gives $k_X/h_Y=XF/YD$.

Multiplying and using intersecting chords gives $MX^2/MY^2=(XC\cdot XF)/(YE\cdot YD)=(MA^2-MX^2)/(MA^2-MY^2)$. Cross multiplication cancels the mixed term and yields $MX=MY$. Since $X,Y$ are distinct, $M$ is their midpoint.

</details>

## HG18

In triangle $ABC$ the internal angle bisectors from $B,C$ meet the opposite sides at $E,F$. If $AB>AC$, prove that $BE>CF$. Deduce that equality of the two bisector lengths forces equality of the two adjacent sides.

<details>
<summary>Hint 1</summary>

Compare each squared length to the product of the adjacent sides. Work first with $BE$ and extend it to the circumcircle.

</details>

<details>
<summary>Hint 2</summary>

Use intersecting chords to show $BE^2=BA\cdot BC-AE\cdot EC$. Then keep the common side fixed while one adjacent side varies.

</details>

<details>
<summary>Solution</summary>

Write $BC=a$, $CA=b$, $AB=c$. Extend $BE$ to meet the circumcircle again at $X$. The triangles $BAE$ and $BXC$ are similar, since the angles at $B$ agree and $\angle BAE=\angle BXC$ by chord $BC$. Hence $BE\cdot BX=BA\cdot BC$. Subtract $BE\cdot EX=AE\cdot EC$ by intersecting chords. The angle bisector theorem gives $AE=bc/(a+c)$ and $EC=ab/(a+c)$, so $BE^2=ac(1-b^2/(a+c)^2)$.

Interchanging $B,C$ gives $CF^2=ab(1-c^2/(a+b)^2)$. Both parentheses are positive by the triangle inequalities. When $c>b$, we have $ac>ab$ and $b/(a+c)<c/(a+b)$. Hence $BE^2>CF^2$, so $BE>CF$. Interchanging the vertices reverses the conclusion if $b>c$. Equal lengths thus force $b=c$.

</details>

## HG19

For every side of a nondegenerate triangle $ABC$, construct the equilateral triangle on its outside. Let $X,Y,Z$ be the centers of the equilateral triangles on $BC,CA,AB$, respectively. Prove that $XYZ$ is equilateral using only rotations and elementary properties of triangles.

<details>
<summary>Hint 1</summary>

Orient $ABC$ counterclockwise. Which rotation about $Z$ takes $A$ to $B$?

</details>

<details>
<summary>Hint 2</summary>

Compose the three clockwise rotations through $120^\circ$ about $Z,X,Y$, in that order. Track a different point after showing that the composition is the identity.

</details>

<details>
<summary>Solution</summary>

Take $ABC$ counterclockwise. The clockwise rotations through $120^\circ$ about $Z,X,Y$ send $A$ to $B$, then $B$ to $C$, then $C$ to $A$. Their composition is the identity. Indeed, the net rotation of every directed segment is $360^\circ$, and since $A$ returns to itself, every segment starting at $A$ returns to itself as well.

Track $Z$. The first rotation fixes it, the second takes it to $T$, and the third takes $T$ back to $Z$. The centers $Z,X$ are distinct. Otherwise the same rotation would carry $A$ to $B$ and $B$ to $C$, forcing $ABC$ to have clockwise orientation. Thus $T\ne Z$.

Now $XZ=XT$ and $\angle ZXT=120^\circ$. Likewise $YT=YZ$ and $\angle TYZ=120^\circ$. The directed turns are both clockwise, with the chord endpoints reversed, so $X,Y$ are on opposite sides of $ZT$. These two isosceles triangles have the same base and vertex angle, so they are congruent. At $Z$ their two base angles of $30^\circ$ add to $60^\circ$, and $ZX=ZY$. Hence $XYZ$ is equilateral.

</details>

## HG20

In a strictly convex quadrilateral $ABCD$ suppose $AB+CD=BC+DA$. Prove that a circle touches all four side segments. In your proof, explain how you exclude a circle that touches only an extension of a side.

<details>
<summary>Hint 1</summary>

Intersect the internal bisectors at $A,B$. You get a circle tangent to three lines. To reach the fourth, allow two tangent lengths to be signed at first.

</details>

<details>
<summary>Hint 2</summary>

Let $T$ be the contact on $AB$. Put $u=BC-BT$ and $v=AD-AT$. Compute the squares of the distances from the center to $C,D$ and project the center onto line $CD$.

</details>

<details>
<summary>Solution</summary>

The internal bisectors at $A,B$ form angles strictly between zero and $90^\circ$ with $AB,BA$ on the same side of $AB$, so they meet at $I$. Its distance $r$ from $AB$ is also its distance from $BC,AD$. The foot $T$ on $AB$ lies inside the segment. Reflection in the bisectors puts the other two contacts on rays $BC,AD$ at distances $BT,AT$ from their origins.

Put $u=BC-BT$ and $v=AD-AT$. We have $u+v=CD$, $IC^2=r^2+u^2$ and $ID^2=r^2+v^2$. If the foot from $I$ to line $CD$ is at signed distance $t$ from $C$ toward $D$, subtraction gives $t^2-(CD-t)^2=u^2-v^2$. Since $CD=u+v>0$, this gives $t=u$ and the distance to $CD$ is $r$.

Neither $u$ nor $v$ can vanish, since that would make two distinct adjacent lines tangent at the same point. Suppose $u<0$. Then $v>0$. Both contact rays at $D$ point along $DA,DC$, placing $I$ inside that angle as the bisector of the two tangent rays passes through the center. But both contact rays at $C$ point opposite $CB,CD$, placing $I$ inside the vertically opposite angle there. The first conclusion puts $I$ on the same side of $CD$ as $A$, the second on the opposite side from $B$. Convexity makes this impossible. The case $v<0$ is identical with the ends reversed. Thus all four contacts lie on the segments.

</details>

## HG21

Let $P$ be strictly inside triangle $ABC$ and let $x,y,z$ be its distances from the lines $BC,CA,AB$. Prove $PA+PB+PC\ge 2(x+y+z)$. Determine all cases of equality.

<details>
<summary>Hint 1</summary>

Reflect $P$ in the angle bisector at $A$. Its distances from the two lines through $A$ exchange places.

</details>

<details>
<summary>Hint 2</summary>

Compare the area of the triangle formed by the reflected point and $B,C$ with the area of $ABC$. The reflected point may lie beyond $BC$.

</details>

<details>
<summary>Solution</summary>

Write $a=BC$, $b=CA$, $c=AB$ and let $P'$ be the reflection in the bisector at $A$. It lies in the open angle $BAC$ with distances $y,z$ from $AB,AC$ respectively. Thus the sum of the areas of $ABP'$ and $ACP'$ is $(cy+bz)/2$.

This sum is $a/2$ times the signed displacement from $A$ to $P'$ perpendicular to $BC$, positive toward $BC$. Indeed, if $P'$ is inside $ABC$ subtract the area of $BCP'$ from that of $ABC$. If it is beyond $BC$, add this area instead. If $P'$ is on $BC$ the same identity holds. The displacement is at most $AP'=AP$. Hence $PA\ge(cy+bz)/a$.

Cycling and adding gives $PA+PB+PC\ge(c/b+b/c)x+(a/c+c/a)y+(b/a+a/b)z$. Every coefficient is at least two by the square of the difference of the two lengths. This proves the bound.

Since all three distances are positive, equality requires $a=b=c$. In an equilateral triangle reflection in an angle bisector preserves the altitude line from that vertex. Equality in every displacement bound therefore requires $P$ to lie on all three altitudes. Their common point indeed gives equality.

</details>

## HG22

In a triangle $ABC$, let $X$ be the third vertex of the equilateral triangle on $BC$ lying on the same side of $BC$ as $A$. Write $K$ for the area of $ABC$. Express $AB^2+AC^2+BC^2-4\sqrt{3}K$ as a single squared distance times a fixed constant. Then prove that among triangles with a fixed sum of squared side lengths the greatest area occurs exactly for equilateral triangles.

<details>
<summary>Hint 1</summary>

The expression vanishes when $A=X$. Use the midpoint of $BC$ and compare the altitudes of $A$ and $X$.

</details>

<details>
<summary>Hint 2</summary>

Project $A$ onto $BC$. Write the square of $AX$ as a sum of a horizontal and a vertical square.

</details>

<details>
<summary>Solution</summary>

Let $M$ be the midpoint of $BC$, $F$ the perpendicular foot from $A$ to line $BC$, $a=BC$ and $h=AF$. The line $MX$ is perpendicular to $BC$ and $MX=\sqrt{3}a/2$. Therefore $AX^2=MF^2+(h-\sqrt{3}a/2)^2$.

Pythagoras at $F$ gives $AB^2+AC^2=2h^2+2MF^2+a^2/2$. This holds even if $F$ is outside the segment, since the two squared horizontal lengths are $(MF+a/2)^2$ and $(MF-a/2)^2$ in some order. Substituting $K=ah/2$ yields $AB^2+AC^2+BC^2-4\sqrt{3}K=2AX^2$.

For any fixed positive sum $S$ of squared side lengths, the area is therefore at most $S/(4\sqrt{3})$. The equilateral triangle with side $\sqrt{S/3}$ attains it. Conversely equality forces $A=X$, as required.

</details>

## HG23

Triangle $ABC$ is scalene and acute, with orthocenter $H$. Let $P$ lie on the open arc $BC$ of its circumcircle avoiding $A$. Reflect $P$ in lines $BC,CA,AB$ to $X,Y,Z$. Prove that the three reflected points lie on a line through $H$. Assume none of the reflected points equals $H$.

<details>
<summary>Hint 1</summary>

Reflect $H$ as well as $P$. Each reflection of $H$ lies on the original circumcircle.

</details>

<details>
<summary>Hint 2</summary>

Use directed angles. If the reflections of $H$ in $BC,CA$ are $U,V$, compare the directions of $UP,VP$ using the point $H$ only after reflecting the lines back.

</details>

<details>
<summary>Solution</summary>

Use directed line angles modulo $180^\circ$. Write $U,V,W$ for the reflections of $H$ in $BC,CA,AB$. The equality $\angle BHC=180^\circ-\angle BAC$ follows from the two altitudes through $B,C$. As $A,U$ lie on opposite sides of $BC$, the quadrilateral $ABUC$ is cyclic. Similarly $V,W$ lie on the same circumcircle.

Let the directions of $BC,CA$ be $s,t$. Since reflection in a line of direction $s$ changes a direction $d$ into $2s-d$, the directions of $HX,HY$ are $2s-\operatorname{dir}(UP)$ and $2t-\operatorname{dir}(VP)$ respectively.

Now $\angle UPV=\angle UCV$ by the circumcircle. The lines $CU,CV$ are the reflections of $CH$ in lines $CB,CA$, so $\angle UCV=2(t-s)$. This means $\operatorname{dir}(VP)-\operatorname{dir}(UP)=2(t-s)$, exactly what is needed for $HX$ and $HY$ to coincide. Repeating the argument at $A$ with $V,W$ gives the result for $Z$.

</details>

## HG24

Points $A,C,B$ lie in that order on a line. Inside the disk of diameter $AB$ place the disk of diameter $AC$. Let $K_0$ be the circle with diameter $CB$. For $n\ge1$ a circle $K_n$ lies inside the large disk, tangent internally to its boundary and externally to the circle on $AC$. It also touches $K_{n-1}$ externally. All these circles are distinct, avoid $A$, and for $n\ge1$ lie in the same open half-plane above $AB$. Prove that the center of $K_n$ is at height $2n$ times its radius above $AB$.

<details>
<summary>Hint 1</summary>

The two fixed circles touch at $A$. Invert about $A$ to make them parallel lines.

</details>

<details>
<summary>Hint 2</summary>

The image of each $K_n$ lies in a strip. What happens to the ratio of a center's height to its radius when you invert a circle that has $A$ outside?

</details>

<details>
<summary>Solution</summary>

Use inversion centered at $A$ with $AP\cdot AP'=1$ and $P'$ on ray $AP$. For a fixed circle with diameter $AS$, if $P$ is on it, then the projection of $AP$ onto $AB$ is $AP^2/AS$ by similar right triangles. Thus the image is the perpendicular to $AB$ at distance $1/AS$ from $A$, with the circle interior going to the side farther from $A$. This follows also by reversing the projection equality or inequality on each ray. Our region therefore becomes a strip of width $w=1/AC-1/AB$.

Each $K_n$ has $A$ outside. If a line through $A$ cuts such a circle at $P,Q$, then $AP\cdot AQ=k$, a positive constant by power of a point. Thus $AP'=AQ/k$. Exchanging $P,Q$ on each secant shows that the inverse circle is simply the original one dilated about $A$ by $1/k$. In particular its height-to-radius ratio is unchanged.

Every image circle touches both edges of the strip, because inversion is one-to-one and preserves unique contacts here. All image radii equal $w/2$, and their centers lie on the midline. The image of $K_0$ is centered on $AB$. Each subsequent center moves one diameter along the midline. The first step goes up and a downward step thereafter would repeat a circle. Hence the height is $nw$, giving the required ratio $2n$.

</details>

## HG25

Let $ABCD$ be a strictly convex cyclic quadrilateral in that order, and let $U,V,W,X$ be the incenters of triangles $ABC,BCD,CDA,DAB$ respectively. Prove that $UVWX$ is a rectangle.

<details>
<summary>Hint 1</summary>

The triangles with incenters $U,V$ have the same circumcircle and share side $BC$. Which circle through $B,C$ also passes through both incenters?

</details>

<details>
<summary>Hint 2</summary>

Use directed angles modulo $180^\circ$. Break the angle from $VU$ to $VW$ into three turns via $VB$ and $VD$. Express the outer two turns using lines through $C$.

</details>

<details>
<summary>Solution</summary>

Let $M$ be the midpoint of the arc $BC$ containing neither $A$ nor $D$. The internal bisector from $A$ passes through $U$ and $M$. The exterior angle theorem gives $\angle BUM=(\angle BAC+\angle ABC)/2$. Also $\angle MBU=\angle MBC+\angle CBU=(\angle BAC+\angle ABC)/2$ by the inscribed angle theorem. Thus $MU=MB=MC$. Replacing $A$ by $D$ yields $MV=MB$, so $B,C,U,V$ are concyclic. The points $U,V$ are distinct because the internal bisectors of $\angle ABC$ and $\angle DBC$ at $B$ differ. Similarly $C,D,V,W$ are concyclic.

Choose orientation so that the turn from $CB$ to $CD$ through the interior at $C$ is counterclockwise. Write $t=\angle BCD$ and $q=\angle BCA$ as positive angles. Use directed line angles modulo $180^\circ$ in what follows. We have $\angle UVB=\angle UCB=-q/2$ and $\angle DVW=\angle DCW=(q-t)/2$ by the two circles and the two bisectors at $C$.

Since $V$ is inside $BCD$, the counterclockwise turn from $VB$ to $VD$ is $180^\circ-(180^\circ-t)/2=90^\circ+t/2$. Adding the three turns gives $\angle UVW=90^\circ$ modulo $180^\circ$. The same argument at each vertex gives four right angles. As all adjacent centers are distinct, this yields a rectangle.

</details>

## HG26

Four circles of positive radii are pairwise externally tangent. Write $a,b,c,d$ for the reciprocals of the radii. Prove $(a+b+c+d)^2=2(a^2+b^2+c^2+d^2)$ by reducing the configuration to one with two parallel lines.

<details>
<summary>Hint 1</summary>

Invert about the contact point of the first two circles. The other two images must have equal radii.

</details>

<details>
<summary>Hint 2</summary>

Measure signed heights of the image centers along the strip, starting from the line of the first two original centers. The heights have a known difference, and their squares can be expressed in terms of $a,b,c,d$.

</details>

<details>
<summary>Solution</summary>

Put the contact point $T$ of the first two circles at the origin, their centers on the horizontal axis, the first to the left. Invert by $TP\cdot TP'=1$ on each ray. The first two circles become vertical lines at horizontal positions $-a/2,b/2$. Indeed, on a circle with diameter $TS$, projection of $TP$ onto $TS$ has length $TP^2/TS$ by right triangle similarity. The inverse therefore has fixed projection $1/TS$. The interiors correspond to the outer half-planes.

Neither remaining circle contains $T$, since three positive disks with disjoint interiors cannot share a contact point. For a circle of radius $r$ and center at distance $L>r$ from $T$, inversion scales that circle about $T$ by $1/(L^2-r^2)$. This follows by exchanging the two intersections on each secant ray, whose distances from $T$ have product $L^2-r^2$.

Hence the two image circles touch both strip boundaries and each other. They have common radius $h=(a+b)/4$ and center coordinates $(m,y),(m,z)$ with $m=(b-a)/4$ and $|y-z|=2h$. Inversion is its own inverse. Applying the scaling formula back to the original circles gives $c=(m^2+y^2-h^2)/h$ and $d=(m^2+z^2-h^2)/h$.

Put $Y=2y$, $Z=2z$. Then $Y^2=ab+(a+b)c$, $Z^2=ab+(a+b)d$ and $|Y-Z|=a+b$. Subtract the two square identities and divide by $Y-Z$ to obtain $(Y+Z)^2=(c-d)^2$. Adding $(Y-Z)^2=(a+b)^2$ gives $(c-d)^2+(a+b)^2=4ab+2(a+b)(c+d)$. Expansion yields the claim.

</details>

## HG27

Six distinct points $A,B,C,D,E,F$ lie in that order on a circle. Lines $AB,CD,EF$ form a nondegenerate triangle, and no two opposite sides of the hexagon are parallel. Prove that $AB\cap DE$, $CD\cap FA$ and $EF\cap BC$ lie on one line. Use an argument with ratios and circle powers.

<details>
<summary>Hint 1</summary>

Use the triangle formed by the three alternating side lines. Each remaining side cuts all three lines of this triangle.

</details>

<details>
<summary>Hint 2</summary>

Multiply the three signed Menelaus identities. At each vertex the product of the two distances measured along one secant equals the corresponding product along the other.

</details>

<details>
<summary>Solution</summary>

Set $U=CD\cap EF$, $V=EF\cap AB$, $W=AB\cap CD$. Write $X=AB\cap DE$, $Y=CD\cap FA$, $Z=EF\cap BC$. None of the nine cuts on the triangle's side lines is a vertex, because no three of the six circle points are collinear. Use directed lengths on each line.

For three collinear cuts $L,M,N$ on $UV,VW,WU$, respectively, the product $(UL/LV)(VM/MW)(WN/NU)$ is $-1$. Indeed, if $f$ is signed distance to the transversal then $UL/LV=-f(U)/f(V)$ by linearity on the line, and the three factors telescope. The converse follows too. Draw the line through the first two cuts. It cannot be parallel to $WU$, for then the first two ratios would multiply to $1$, forcing the impossible finite ratio $WN/NU=-1$. Its third cut is uniquely determined by that ratio.

Apply the identity to $(E,X,D)$, $(F,A,Y)$ and $(Z,B,C)$. Their product equals $-1$. In that product, apart from $(UZ/ZV)(VX/XW)(WY/YU)$, the factors group as $(UE\cdot UF)/(DU\cdot CU)$, $(VA\cdot VB)/(EV\cdot FV)$ and $(WD\cdot WC)/(AW\cdot BW)$. Each is $1$ by the power of the corresponding vertex, since reversing both factors preserves the sign. The converse just proved gives the collinearity of $Z,X,Y$.

</details>

## HG28

Let $P$ be a point strictly inside equilateral triangle $ABC$ with $PA=3$, $PB=4$ and $PC=5$. Determine the side length of $ABC$ and prove that a configuration with these data exists. Do not use trigonometry.

<details>
<summary>Hint 1</summary>

Rotate $P$ around $A$ through $60^\circ$ in the direction that takes $B$ to $C$. Call the image $Q$.

</details>

<details>
<summary>Hint 2</summary>

Triangle $PQC$ has sides 3, 4 and 5. Locate $C$ on the correct side of $PQ$, then reverse the construction. Check that the constructed $P$ lies inside all three sides.

</details>

<details>
<summary>Solution</summary>

Take $ABC$ counterclockwise. The counterclockwise rotation through $60^\circ$ about $A$ sends $B$ to $C$ and $P$ to $Q$. Then $APQ$ is equilateral and $PQ=3$, $QC=4$, $PC=5$. Thus $QC$ is perpendicular to $PQ$. Since $AP$ is inside $\angle BAC$, the ray $AC$ is strictly between $AP$ and $AQ$. Ray $AC$ therefore meets segment $PQ$. Every point of that segment has distance at most 3 from $A$. In contrast, $AC>PC=5$ because the disk centered at $C$ of radius $AC$ contains the triangle and its interior lies strictly inside the disk. Thus $C$ is beyond that crossing on the opposite side of $PQ$ from $A$.

Place $P=(0,0)$ and $Q=(3,0)$ with $A$ above the horizontal axis. Then $A=(3/2,3\sqrt{3}/2)$ and $C=(3,-4)$. The desired squared side is $AC^2=(3/2)^2+(4+3\sqrt{3}/2)^2=25+12\sqrt{3}$.

Conversely take these points, then rotate $C$ clockwise by $60^\circ$ about $A$ to $B$. This yields an equilateral triangle and $PB=QC=4$. To check interiority, write $H=3\sqrt{3}/2$. The horizontal from $P$ meets $AC$ to its right. The clockwise rotation of $C$ gives $B=(-2\sqrt{3},-2)$ by the elementary projections of a $60^\circ$ turn. The horizontal meets $AB$ at abscissa $(-2\sqrt{3}H+3)/(H+2)<0$. Since $B,C$ lie below this horizontal and $A$ above, $P$ is strictly inside. The side length is $\sqrt{25+12\sqrt{3}}$.

</details>

## HG29

The incircle of a scalene triangle $ABC$ has center $I$ and touches $BC,CA,AB$ at $D,E,F$. Reflect each contact point in the midpoint of its side to obtain $D',E',F'$. Prove that $AD',BE',CF'$ are concurrent at a point $N$, and determine the order and ratio in which the centroid $G$ divides $IN$.

<details>
<summary>Hint 1</summary>

Assign positive masses to $A,B,C$ so that the balance point of the masses at $B,C$ is $D'$. Use the same rule at the other two sides.

</details>

<details>
<summary>Hint 2</summary>

Write $a=BC,b=CA,c=AB$ and let $s$ be the semiperimeter. The incenter is the balance point for masses $a,b,c$. Try combining those masses with the ones that locate $N$.

</details>

<details>
<summary>Solution</summary>

Write $a=BC,b=CA,c=AB$ and $s=(a+b+c)/2$. Equal tangents from each vertex give $BD=BF=s-b$, $CD=CE=s-c$ and $AE=AF=s-a$. Thus $BD'/D'C=(s-c)/(s-b)$. Give $A,B,C$ masses $s-a,s-b,s-c$, all positive. The weighted average of $B,C$ is precisely $D'$, as the distances to two points are inversely proportional to their masses. The average of all three therefore lies on $AD'$. Applying this at all vertices proves concurrence at the weighted average $N$.

For clarity, a weighted average here is the sum of position vectors multiplied by their masses, divided by the total mass. For a point inside the triangle, its weights can be taken as the three opposite subtriangle areas. Indeed, the line from $A$ through the point cuts $BC$ in the inverse ratio of the weights at $B,C$, by comparing areas with the same height. The same holds from $B$, identifying the weighted average uniquely.

The incenter has equal distances to all sides, so its three weights are $a,b,c$. Combine this system with the one for $N$. Each vertex now carries mass $s$, hence the new average is $G$. The masses located at $I,N$ have totals $2s,s$, so $G$ lies between $I,N$ with $IG:GN=1:2$. The points are distinct since equal normalized weights would require all three sides to be equal.

</details>

## HG30

In a scalene triangle $ABC$ write $a=BC,b=CA,c=AB$. Prove that exactly two points $P$ in the plane satisfy $a\cdot PA=b\cdot PB=c\cdot PC$. If they are $P,Q$ and the circumcenter and circumradius are $O,R$, prove that $P,Q$ lie on the same ray from $O$ and $OP\cdot OQ=R^2$.

<details>
<summary>Hint 1</summary>

Invert about $A$ with unit radius. Compare the distances between the images of $B,C,P$.

</details>

<details>
<summary>Hint 2</summary>

The image of a solution completes an equilateral triangle. To relate the two solutions, invert about the circumcircle instead and check which distance ratios survive.

</details>

<details>
<summary>Solution</summary>

No vertex is a solution. For inversion about $A$ defined by $AX\cdot AX'=1$ along each ray, we have $X'Y'=XY/(AX\cdot AY)$. Indeed, $AX'Y'$ and $AYX$ are similar by proportional sides and the common angle. If the points are collinear the formula follows directly by adding or subtracting the two inverse distances.

For a solution $P$, the image lengths satisfy $P'B'=PB/(PA\cdot c)=a/(bc)$ and $P'C'=PC/(PA\cdot b)=a/(bc)$. This is also $B'C'$. Conversely each equilateral completion gives the two required ratios on undoing the inversion. Neither completion is $A$ because $AB'\ne AC'$. Thus there are exactly two solutions.

Neither solution lies on the circumcircle. Indeed, a point $P$ on that circle distinct from the vertices would give collinear $P',B',C'$. To see this, if $S$ is the antipode of $A$, then projection of $AP$ onto $AS$ has length $AP^2/AS$ by right triangle similarity, so all images have projection $1/AS$. The formula also holds at $S$ directly.

The center $O$ cannot be a solution since the sides are unequal. Now invert $P$ about the circumcircle, obtaining $T$ on ray $OP$ with $OT=R^2/OP$. This inversion fixes the three vertices. The same distance formula, scaled by $R^2$, multiplies all three distances from $P$ to the vertices by $R/OP$. Hence $T$ is a solution distinct from $P$, forcing $T=Q$.

</details>

## HG31

One triangle is inscribed in a circle $\Gamma$ and has a smaller circle $\omega$ as its incircle. Pick any $A$ on $\Gamma$ and draw the two tangents from $A$ to $\omega$. Let their second intersections with $\Gamma$ be $B,C$. Prove that $\omega$ is also the incircle of $ABC$.

<details>
<summary>Hint 1</summary>

Call the two centers $O,I$ and the two radii $R,r$. If ray $AI$ meets $\Gamma$ again at $M$, the product $AI\cdot IM$ is independent of $A$.

</details>

<details>
<summary>Hint 2</summary>

For the newly drawn triangle let its actual incenter be $J$. Show $JM=MB$, then relate $MB$ to the distance from $I$ to $AB$ using a right triangle in $\Gamma$.

</details>

<details>
<summary>Solution</summary>

The disk of $\omega$ lies strictly inside $\Gamma$ because it lies in the original triangle and contains none of its vertices. Both tangent rays through the contacts thus enter the outer disk, and their second intersections are distinct. Let $O,I$ denote the centers of $\Gamma,\omega$ and $R,r$ their radii. The ray $AI$ bisects the angle between the tangent rays. Let its second intersection with $\Gamma$ be $M$.

Write $J$ for the actual incenter of $ABC$. The points $I,J$ are both on the open segment $AM$, and $M$ is the midpoint of the arc $BC$ avoiding $A$. We have $JM=MB$ since $\angle MBJ=\angle MBC+\angle CBJ=(\angle BAC+\angle ABC)/2=\angle BJM$, using the inscribed angle theorem and then the exterior angle theorem.

Let $S$ be the antipode of $M$ and $F$ the projection of $I$ on $AB$. The right triangles $AIF$ and $SMB$ are similar because $\angle MSB=\angle MAB$. Indeed the arc $MB$ avoiding $A$ has measure $\angle BAC<180^\circ$, so $S$ is on the same arc of chord $MB$ as $A$. Thus $AI\cdot MB=2Rr$.

Apply these same two triangle arguments first at a vertex of the original triangle, for which $I=J$. They give $R^2-OI^2=AI\cdot IM=2Rr$ by intersecting chords. The left side depends only on the circles. Hence for our arbitrary $A$ we again have $AI\cdot IM=2Rr=AI\cdot MB$. Thus $IM=MB=JM$, forcing $I=J$. Its distance to $AB$ is $r$, proving the claim.

</details>

## HG32

In an acute scalene triangle $ABC$, let $O,H,I$ be the circumcenter, orthocenter and incenter, and $R,r$ the circumradius and inradius. Write $N$ for the midpoint of $OH$. Prove that the circle with center $N$ and radius $R/2$ is internally tangent to the incircle. Derive the center-distance identities you need.

<details>
<summary>Hint 1</summary>

Weight the vertices by the opposite side lengths. The weighted center is $I$. Use this to compare squared distances from the vertices to $O,H$ and $I$.

</details>

<details>
<summary>Hint 2</summary>

With $a=BC$, $b=CA$, $c=AB$ and $s$ the semiperimeter, put $x=s-a$, $y=s-b$, $z=s-c$. Express $AI^2$ using $x$ and $r$. For $AH^2$, use the antipode of $A$. Finally use the median identity in triangle $OIH$.

</details>

<details>
<summary>Solution</summary>

Write $a=BC,b=CA,c=AB$, $2s=a+b+c$, and $x=s-a$, $y=s-b$, $z=s-c$. Thus $x+y+z=s$ and $a=y+z$, with cyclic analogues. Let $K$ be the area. The elementary area formulas $K=rs$ and $K=abc/(4R)$ follow respectively by joining $I$ to the vertices and by comparing an altitude triangle with a right triangle on a circumdiameter. In the latter comparison the altitude from $A$ divided by $AB$ equals $AC/(2R)$, since the two acute angles subtend chord $AC$. Also $K^2=sxyz$ by Heron's formula. Hence $xyz=sr^2$ and $abc=4Rrs$.

Use position vectors with origin $O$ and denote the vertex vectors by $A,B,C$ as well. The point $I$ is the weighted average of the vertices with weights $a,b,c$, since these are proportional to the opposite subtriangle areas with common height $r$. To see the area rule, expand the area of the triangle as a sum of the three signed areas at a variable point. Each signed area divided by $K$ is affine in that point, equals one at its opposite vertex and zero at the other two, so these are exactly its affine coordinates.

For any $P$ we therefore have $\sum a\,PA^2=2s\,PI^2+\sum a\,IA^2$, where all sums are cyclic. The cross terms in the square expansion about $I$ cancel since $\sum a(A-I)=0$. Let $T=\sum a\,IA^2/(2s)$. The tangent length from $A$ to the incircle is $x$, so $IA^2=x^2+r^2$. Expansion gives $\sum a x^2=(y+z)x^2+(z+x)y^2+(x+y)z^2=abc-2xyz$. Therefore $T=abc/(2s)=2Rr$. Taking $P=O$ now gives $OI^2=R^2-2Rr$.

Let $A'$ be the antipode of $A$. Since $BA'\parallel CH$ and $CA'\parallel BH$ by right angles, $BHCA'$ is a parallelogram. Its diagonal midpoints give $H=A+B+C$ and $AH^2=|B+C|^2=4R^2-a^2$. Expanding the squared norm of the sum gives $OH^2=9R^2-(a^2+b^2+c^2)$. Taking $P=H$ in the weighted identity gives $IH^2=4R^2-\sum a^3/(2s)-2Rr$.

The median identity now yields $NI^2=(OI^2+IH^2)/2-OH^2/4=R^2/4-2Rr+(\sum a^2(s-a))/(4s)$. To simplify the last numerator, expand $\sum a^2x=\sum x(y+z)^2=\sum ax^2+6xyz=abc+4xyz$. Hence $NI^2=R^2/4-Rr+r^2=(R/2-r)^2$.

Finally $OI^2=R^2-2Rr$ gives $R\ge 2r$. Equality would put $O=I$, making the three side chords equidistant from $O$ and thus equal, contrary to the hypothesis. So $R/2>r$ and $NI=R/2-r$, precisely internal tangency.

</details>
