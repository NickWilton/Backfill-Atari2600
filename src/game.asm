; Everything that happens between two pictures.
        subroutine
GameInit
        lda PAGE+0
        ldx #MAXHOLES-1
        lda #0
.holes  sta HOLET-WP,x
        dex
        bpl .holes
        jmp JackStart

        subroutine
GameTick
        lda hold
        bne .paused
        jsr HoleTick
        jsr JackTick
.paused rts
