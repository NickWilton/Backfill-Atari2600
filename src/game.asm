; Everything that happens between two pictures.
        subroutine
GameInit
        lda PAGE+0
        ldx #MAXHOLES-1
        lda #0
.holes  sta HOLET-WP,x
        dex
        bpl .holes
        ldx #MAXGUARDS-1
.cold   sta HOT-WP,x
        dex
        bpl .cold
        jmp PlanReset

        subroutine
GameTick
        lda hold
        bne .paused
        lda jackDead
        bne .frozen
        lda frame               ; the embers that guards carry get hotter: every guard has his turn once in 64 frames
        and #15
        bne .holeTick
        lda frame
        lsr
        lsr
        lsr
        lsr
        and #MAXGUARDS-1
        tax
        lda PAGE+0
        lda HOT,x
        beq .holeTick
        sec
        sbc #1
        sta HOT-WP,x
.holeTick
        jsr HoleTick
.frozen jmp JackTick
.paused rts
