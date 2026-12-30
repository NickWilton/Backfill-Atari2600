; How a guard chooses where to go.
;
; Looks along the row a guard is on (or about to be on), column by column, for ways up and down,
; and stops when the frame has no time left. A full look usually takes one to three frames.
; Holes look like solid floor to a guard.
; How much time each part needs, in 64-cycle timer steps. If there is less, it waits for the next
; frame. The column it had got to is then looked at again.
PICKTIME  = 8
COLUMNTIME = 4                  ; plain floor
WAYTIME   = 10                  ; one way off this row
FINISHTIME = 7
OPTIONEND = 5                   ; what follows the look along a ladder or a drop
HALFWAY   = $40                 ; in tCol: on a ladder, the way up has been looked at
LOOKED    = $40                 ; in tEnd: the whole row has been looked at, only the choice is left

        subroutine
GuardThink
        lda hold
        ora jackDead
        bne .rts
        lda guards
        beq .rts
        lda INTIM
        bmi .rts                ; the timer has run out and wrapped round
        cmp #COLUMNTIME+2
        bcc .rts
        lda tRow
        bpl .resume
        jmp PickGuard
.rts    rts

.resume lda tWho
        sta who
        lda #OPTIONEND
        sta spare
        bit tEnd
        bmi .look
        bvc .look
        jmp .finish
.look   ldy tRow
        lda #>TILEMAP
        sta ptr+1
        sta ptr2+1
        lda TMapBase,y
        sta ptr
        lda TMapPage,y
        sta pgHere
        lda TMapBase+1,y
        sta ptr2
        lda TMapPage+1,y        ; (the bottom row is always bedrock, so nobody is ever on it)
        sta pgBelow

.column lda INTIM
        cmp #COLUMNTIME
        bcc .rts
        lda tCol
        and #$3F
        tay
        cpy #COLS
        bcs .stop
        ldx pgHere
        lda PAGE,x
        lda (ptr),y
        and #TILE
        tax
        cpy tStart
        beq .enter
        lda TWalk,x
        beq .stop
.enter  stx gHere
        ldx pgBelow
        lda PAGE,x
        lda (ptr2),y
        and #TILE
        sta gBelow
        ldx gHere
        cpx #T_LADDER
        beq .ladder
        cpx #T_ROPE
        bne .floor
        jmp .rope
.floor  ldx gBelow
        lda GFloor,x
        beq .edge
        lsr
        bcs .next               ; plain floor
        lda INTIM
        cmp #WAYTIME
        bcc .rts2
        lda #0                  ; the top of a ladder
        ldx #P_DOWN
        jsr Option
.next   lda tCol
        and #$3F
        tay
        bit tEnd
        bmi .leftward
        iny
        sty tCol
        bne .column
.leftward
        dey
        sty tCol
        bpl .column
        bmi .stop               ; the left edge of the map

.rts2   rts

.edge   lda INTIM
        cmp #WAYTIME
        bcc .rts2
        lda #2                  ; a ledge: he can step off it but not walk on
        ldx #P_DOWN
        jsr Option
        lda tCol
        cmp tStart
        beq .next
.stop   bit tEnd
        bpl .looked
        ldy tCol                ; left side done, now the right
        iny
        sty tEnd
        ldy tStart
        iny
        sty tCol
        jmp .column

.ladder lda INTIM
        cmp #WAYTIME
        bcc .rts1
        bit tCol
        bvs .halfway
        ldx tCol
        ldy tRow
        dey
        bmi .noUp
        jsr TGetTile
        tay
        lda TWalk,y
        beq .noUp
        lda #0
        ldx #P_UP
        jsr Option
.noUp   lda tCol
        ora #HALFWAY
        sta tCol
        jmp .column
.halfway
        lda tCol
        and #$3F
        sta tCol
        bpl .down
.rope   lda INTIM
        cmp #WAYTIME
        bcc .rts1
.down   ldy gBelow
        lda TWalk,y
        beq .next
        lda #0
        cpy #T_LADDER
        beq .climb
        lda #2
.climb  ldx #P_DOWN
        jsr Option
        jmp .next
.rts1   rts

.looked lda tEnd                ; kept, in case the choice has to wait for the next frame
        ora #LOOKED
        sta tEnd
.finish lda INTIM
        cmp #FINISHTIME
        bcc .rts1
        lda tEnd
        and #LOOKED-1
        sta tEnd
        ldx tWho                ; is he still going to be on that row?
        ldy guardState,x
        lda ThinkRow,y
        beq .drop
        lda guardHi,x
        cpy #G_UP
        bne .row
        lda guardLo,x
.row    cmp tRow
        bne .drop
        lda PAGE+0
        ldy HOME,x
        iny
        beq .hunt               ; only a watchman has a floor to keep to
        lda PAGE+3
        dey
        cpy tRow
        beq .watch
        lda GRUN                ; away from it he is like any other guard
        sta RUNSP-WP,x
.hunt   ldy tRow
        cpy jackRow
        bne .choose
        lda jackCol             ; on Jack's row with nothing in between: straight at him
        cmp tEnd
        bcc .choose
        cmp tCol
        bcc .set
.choose lda tBestPlan
        ldy tBest
        cpy #WAITCOST
        bcc .set
        bne .alt
        lda guardPlan,x         ; the way is taken. He waits near it, but for one second in four he may leave this row by another way: maybe
        cmp #NOPLAN             ; he is in the way himself. Guards never pass each other, so one of them has to step aside
        beq .stuck
        and #P_DETOUR           ; once on his way he sees it through
        bne .alt
.stuck  lda frame
        and #$C0
        bne .prowl
.alt    lda tAltPlan
        ldy tAlt
        cpy #$FF
        bne .set
.prowl  jsr Pace
.set    sta guardPlan,x
.drop   lda #$FF
        sta tRow
        jmp GuardThink          ; the next guard, if there is time

; A watchman on his own floor: charges when nothing is between him and Jack, or walks from one end to the other
.watch  cpy jackRow
        bne .patrol
        lda jackCol
        cmp tEnd
        bcc .patrol
        cmp tCol
        bcs .patrol
        pha
        lda #CHARGE
        sta RUNSP-WP,x
        pla
        bpl .set
.patrol lda GRUN
        sta RUNSP-WP,x
        lda guardX,x
        lsr
        lsr
        sta gCost               ; where he is
        ldy tCol
        dey                     ; the right end
        lda guardPlan,x
        cmp tEnd
        bne .right
        cmp gCost               ; going to the left end: turn round once he is there
        bne .set
.goRight
        tya
        bpl .set
.right  cpy gCost
        bne .goRight
        lda tEnd
        bpl .set

.rtsH   rts

; After a level has been loaded: splits the kinds of guard from their columns and gives each his colours, speed and floor
GuardSetUp
        lda PAGE+3
        ldx #KINDSIZE-1
.tint   lda SceneTint,x
        sta HotCol-WP,x
        dex
        bpl .tint
        ldx guards
.guard  dex
        bmi .rtsH
        lda guardX,x
        and #3
        tay
        eor guardX,x
        sta guardX,x
        lda KindTint,y
        sta TINTLO-WP,x
        lda GCLIMB
        sec
        sbc KindClimb,y
        sta CLIMBSP-WP,x
        lda #0
        sta STEPACC-WP,x
        lda GRUN
        cpy #K_HOT
        bne .notHot
        jsr Hotter
.notHot cpy #K_HEAVY
        bne .notHeavy
        sbc #SLOWER             ; (carry is set)
.notHeavy
        sta RUNSP-WP,x
        lda #$FF
        cpy #K_WATCH
        bne .home
        lda guardLo,x
.home   ldy PAGE+0
        sta HOME-WP,x
        ldy PAGE+3
        jmp .guard

WAITCOST = $FE
WAITTURN = $3F
WAITLATE = $80                  ; dearer than any way that is free

; The next guard to think about: first anyone without a plan, otherwise take turns
        subroutine
PickGuard
        lda INTIM
        cmp #PICKTIME
        bcc .rts
        lda #$FF
        sta gRow
        lda guards
        sta gCol
        ldx tWho
.guard  inx
        cpx guards
        bcc .in
        ldx #0
.in     ldy guardState,x
        lda ThinkRow,y
        beq .next
        lda guardPlan,x
        cmp #NOPLAN
        beq .found
        ldy gRow
        bpl .next
        stx gRow
.next   dec gCol
        bne .guard
        ldx gRow
        bmi .rts
.found  stx tWho
        lda guardX,x
        ldy guardState,x
        cpy #G_LEFT             ; start from the tile he is moving to
        beq .left
        clc
        adc #3
.left   lsr
        lsr
        sta tStart
        sta tCol
        lda guardHi,x
        cpy #G_UP
        bne .row
        lda guardLo,x
.row    sta tRow
        lda #$FF
        sta tEnd
        sta tBest
        sta tAlt
        jmp GuardThink
.rts    rts

; Weighs up one way off this row: X = P_UP or P_DOWN, A = extra cost
        subroutine
Option  stx gDir
        sta gCost
        lda tCol                ; walking there...
        sec
        sbc tStart
        bcs .pos1
        eor #$FF
        adc #1
.pos1   clc
        adc gCost
        sta gCost
        lda tCol                ; ...plus how far that is from Jack
        sec
        sbc jackCol
        bcs .pos2
        eor #$FF
        adc #1
.pos2   clc
        adc gCost
        sta gCost
        bit gDir                ; is the way free, all the way?
        bvs .up
        lda gBelow
        cmp #T_LADDER
        beq .climb
        ldy tRow                ; off a ledge, or letting go of a ladder or a rope
        lda gHere
        cmp #T_LADDER
        beq .below
        cmp #T_ROPE
        bne .fall
.below  iny
.fall   sty rRow
        jsr TLand
        jmp .known
.climb  jsr TRunDown
        jmp .known
.up     jsr TRunUp
.known  bcs .sure
        lda INTIM               ; "no" for lack of time says nothing about the way: on with this column in the next frame
        cmp spare
        bcc .enough
        clc
.sure   ldx tWho
        php
        lda guardHas,x          ; would this undo the detour he has just made?
        and #P_DETOUR
        beq .fresh
        lda guardHas,x
        and #$1F
        sec
        sbc tCol
        clc
        adc #1
        cmp #3                  ; the same ladder, or stepping off beside it
        bcs .fresh
        lda guardHas,x
        asl                     ; bit 7: he went down
        eor gDir
        bpl .fresh
.undo   lda gCost
        ora #$40
        sta gCost
        bne .other
.fresh  lda jackRow             ; does it lead towards Jack?
        cmp tRow
        beq .other
        lda #P_UP
        bcc .towards
        lda #P_DOWN
.towards
        cmp gDir
        bne .other
        plp
        bcs .free
        lda tBest               ; right way, but someone is there
        cmp #$FF
        bne .rts
        lda #WAITCOST
        sta tBest
.rts    rts
.enough pla
        pla
        rts
.free   lda gCost
        cmp tBest
        bcs .rts
        sta tBest
        lda tCol
        ora gDir
        sta tBestPlan
        rts
.other  lda gCost
        ldx gDir
        plp
        bcs .open
        lda frame               ; someone is there: go and wait for them to move. For one second
        cmp #$40                ; in four he rather gives up and undoes his detour, or two guards
        lda #WAITTURN           ; could wait for each other for ever. If there is nothing to undo
        bcs .queue              ; he stays, so that he is there when the way comes free
        ldx tWho
        lda guardHas,x
        bmi .rts                ; but not with an ember: that he can only put down on a floor
        lda #WAITLATE
.queue  ldx #0
.open   cmp tAlt
        bcs .rts
        sta tAlt
        txa
        beq .wait
        ora #P_DETOUR
.wait   ora tCol
        sta tAltPlan
        rts

; Nowhere to go: he paces up and down below or above Jack, or at the end of his row that is nearest to him, and changes
; direction about once a second. Returns the column in A.
PACE    = 6                     ; columns: more than he walks in that time, so that he hardly ever stands still
        subroutine
Pace    ldy tCol
        dey
        sty gCost               ; the last column he can reach
        tya
        sec
        sbc #PACE
        bcs .room
        lda #0
.room   sta gDir                ; the left end of his walk: no further right than this,
        lda jackCol             ; Jack in the middle if possible,
        sec
        sbc #PACE/2
        bcs .inside
        lda #0
.inside cmp gDir
        bcc .notRight
        lda gDir
.notRight
        cmp tEnd                ; and only where he can go
        bcs .notLeft
        lda tEnd
.notLeft
        sta gDir
        txa                     ; every other guard the other way round
        lsr
        lda frame
        bcc .even
        eor #$40
.even   and #$40
        beq .toLeft
        lda gDir
        clc
        adc #PACE
        cmp gCost
        bcc .rts
        lda gCost
        rts
.toLeft lda gDir
.rts    rts

; May he plan in this state? No while he is in a hole or destroyed.
ThinkRow .byte 1,1,0,0,0,1,1,1,1,1,0,0
; Tiles:       empty stone bedrock ladder rope ember false exit hole plugged
TWalk   .byte    1,  0,    0,      1,    1,   1,    1,    1,   0,   0   ; can step into
GFloor  .byte    0,  1,    1,      2,    0,   0,    0,    0,   1,   1   ; 1 walks over it, 2 ladder top
