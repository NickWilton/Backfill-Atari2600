; Everything that happens between two pictures.
        subroutine
GameInit
        lda PAGE+0
        ldx #MAXHOLES-1
        lda #0
.holes  sta HOLET-WP,x
        dex
        bpl .holes
        jmp PlanReset

        subroutine
GameTick
        lda hold
        bne .paused
        lda jackDead
        bne .frozen
        jsr HoleTick
.frozen jmp JackTick
.paused rts
