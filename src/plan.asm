; Works out, for each tile row, when the screen code must move the guard sprite.
; Relies on the one-guard-per-row rule: a guard partway between two rows owns both.
        subroutine
PlanReset                       ; all rows, when a level starts
        ldx #26
.reset  lda #<(moveNone-1)
        sta rowJump,x
        lda #>(moveNone-1)
        sta rowJump+1,x
        dex
        dex
        bpl .reset
        lda #<(mapDone-1)
        sta rowJump+28
        lda #>(mapDone-1)
        sta rowJump+29
        lda PAGE+0
        lda #0
        ldx #MAXGUARDS-1
.none0  sta PLANNED-WP,x
        dex
        bpl .none0
        ldx #ROWS-1
.flat   sta NUDGE-WP,x
        dex
        bpl .flat
        rts

PlanRows
        lda PAGE+0
        ldx #MAXGUARDS-1
.undo   ldy PLANNED,x           ; last picture's moves
        lda #<(moveNone-1)
        sta rowJump,y
        lda #>(moveNone-1)
        sta rowJump+1,y
        tya
        lsr
        tay
        lda Flip,y
        tay
        lda #0
        sta NUDGE-WP,y
        dex
        bpl .undo

        ldx guards
        beq .none
        dex
.guard  ldy guardY,x
        cpy #$F0
        bcs .gone
        lda RowOf,y
        tay
        asl
        sta PLANNED-WP,x
        sta tmp
        lda Flip,y
        sta tmp+1
        ldy guardX,x
        lda GuardPos,y
        ldy tmp+1
        pha
        and #$F0
        sta NUDGE-WP,y
        pla
        and #$0F
        tay
        stx tmp+2
        ldx tmp
        lda MoveLo,y
        sta rowJump,x
        lda MoveHi,y
        sta rowJump+1,x
        ldx tmp+2
.gone   dex
        bpl .guard
.none   rts

Flip    .byte 13,12,11,10,9,8,7,6,5,4,3,2,1,0
MoveLo  .byte <(move0-1),<(move1-1),<(move2-1),<(move3-1),<(move4-1),<(move5-1),<(move6-1),<(move7-1)
MoveHi  .byte >(move0-1),>(move1-1),>(move2-1),>(move3-1),>(move4-1),>(move5-1),>(move6-1),>(move7-1)
