; Works out, for each tile row, when the screen code must move the guard sprite.
; Relies on the one-guard-per-row rule: a guard partway between two rows owns both.
        subroutine
PlanRows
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
        ldx #ROWS-1
.flat   sta NUDGE-WP,x
        dex
        bpl .flat

        ldx guards
        beq .none
        dex
.guard  ldy guardY,x
        lda RowOf,y
        sta tmp
        ldy guardX,x
        lda GuardPos,y
        sta tmp+1
        lda #ROWS-1
        sec
        sbc tmp
        tay
        lda tmp+1
        and #$F0
        sta NUDGE-WP,y
        lda tmp+1
        and #$0F
        tay
        asl tmp
        stx tmp+2
        ldx tmp
        lda MoveLo,y
        sta rowJump,x
        lda MoveHi,y
        sta rowJump+1,x
        ldx tmp+2
        dex
        bpl .guard
.none   rts

MoveLo  .byte <(move0-1),<(move1-1),<(move2-1),<(move3-1),<(move4-1),<(move5-1),<(move6-1),<(move7-1)
MoveHi  .byte >(move0-1),>(move1-1),>(move2-1),>(move3-1),>(move4-1),>(move5-1),>(move6-1),>(move7-1)
