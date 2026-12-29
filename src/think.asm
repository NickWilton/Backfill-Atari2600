; How a guard chooses where to go.
;
; Looks along the row a guard is on (or about to be on), column by column, for ways up and down,
; and stops when the frame has no time left. A full look usually takes one to three frames.
; Holes look like solid floor to a guard.
; How much time each part needs, in 64-cycle timer steps. If there is less, it waits for the next
; frame. The column it had got to is then looked at again.
PICKTIME  = 8
COLUMNTIME = 4                  ; plain floor
WAYTIME   = 8                   ; one way off this row
FINISHTIME = 5
HALFWAY   = $40                 ; in tCol: on a ladder, the way up has been looked at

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
        ldy tRow
        lda #>TILEMAP
        sta ptr+1
        sta ptr2+1
        lda TMapBase,y
        sta ptr
        lda TMapPage,y
        sta pgHere
        lda TMapBase+1,y
        sta ptr2
        lda TMapPage+1,y
        sta pgBelow
        cpy #ROWS-1
        bne .column
        lda #<Bedrock           ; under the bottom row
        sta ptr2
        lda #>Bedrock
        sta ptr2+1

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
        tax
        cpy tStart
        beq .enter
        lda TWalk,x
        beq .stop
.enter  stx gHere
        ldx pgBelow
        lda PAGE,x
        lda (ptr2),y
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
        bpl .finish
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

.finish lda INTIM
        cmp #FINISHTIME
        bcc .rts1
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
        lda jackCol             ; the nearest he can get to Jack's column on this row
        cmp tEnd
        bcs .notLeft
        lda tEnd
        bcc .near
.notLeft
        cmp tCol
        bcc .near
        ldy tCol
        dey
        tya
.near   ldy tRow
        cpy jackRow
        bne .choose
        cmp jackCol
        beq .set                ; a clear run at him
.choose ldy tBest
        cpy #WAITCOST
        beq .set                ; the way is taken: wait as close as possible
        bcs .noWay
        lda tBestPlan
        jmp .set
.noWay  ldy tAlt
        cpy #$FF
        beq .set
        lda tAltPlan
.set    sta guardPlan,x
.drop   lda #$FF
        sta tRow
        jmp GuardThink          ; the next guard, if there is time
WAITCOST = $FE
WAITTURN = $3F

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
        ldx tWho
        ldy tRow                ; is the next row free?
        dey
        bit gDir
        bvs .up
        iny
        iny
.up     tya
        jsr TRowFree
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
        and #$C0                ; in four he may give up and undo his detour instead, or two
        beq .rts                ; guards could wait for each other for ever
        lda #WAITTURN
        ldx #0
.open   cmp tAlt
        bcs .rts
        sta tAlt
        txa
        beq .wait
        ora #P_DETOUR
.wait   ora tCol
        sta tAltPlan
        rts

; May he plan in this state? No while he is in a hole or destroyed.
ThinkRow .byte 1,1,0,0,0,1,1,1,1,1,0,0
; Tiles:       empty stone bedrock ladder rope ember false exit hole plugged
TWalk   .byte    1,  0,    0,      1,    1,   1,    1,    1,   0,   0   ; can step into
GFloor  .byte    0,  1,    1,      2,    0,   0,    0,    0,   1,   1   ; 1 walks over it, 2 ladder top
Bedrock ds COLS,T_BED
