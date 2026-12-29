; Stand-in game logic for the timing ROM: Jack flies freely under joystick control
; and three guards follow fixed paths, one of them up and down a ladder.
        subroutine
GameInit
        lda #$FF
        sta guardClimb
        lda #52
        sta jackX
        lda #84
        sta jackY
        ldx #GUARDS-1
.g      lda StartX,x
        sta guardX,x
        lda StartY,x
        sta guardY,x
        dex
        bpl .g
        lda PAGE+3
        ldx #ARTSIZE-1
.shape  lda ArtRom,x
        sta JackArt-WP,x
        dex
        cpx #$FF
        bne .shape
        lda PAGE+0
        ldx #59
.hud    lda HudTest,x
        sta HUD-WP,x
        dex
        bpl .hud
        rts
StartX  .byte 32,104,56
StartY  .byte 48,84,120

        subroutine
GameTick
        lda hold                ; the tests set this to place sprites themselves
        beq .run
        rts
.run    ldy #11                 ; standing: middle running frame
        lda SWCHA
        asl
        bcs .noR
        ldx #0
        stx jackDir
        ldx jackX
        cpx #108
        bcs .noR
        inc jackX
        ldy #0
.noR    asl
        bcs .noL
        ldx #8
        stx jackDir
        ldx jackX
        beq .noL
        dec jackX
        ldy #0
.noL    asl
        bcs .noD
        ldx jackY
        cpx #156
        bcs .noD
        inc jackY
        ldy #33
.noD    asl
        bcs .noU
        ldx jackY
        beq .noU
        dec jackY
        ldy #33
.noU    cpy #0                  ; running: step through three frames
        bne .pose
        lda jackX
        lsr
        and #3
        tax
        ldy RunArt,x
.pose   sty jackArt

        ldx #0                  ; guards 0 and 2 walk, guard 1 climbs
        jsr Walk
        ldx #2
        jsr Walk
        lda frame
        lsr
        bcs .step
        lda guardY+1
        clc
        adc guardClimb
        sta guardY+1
        cmp #60
        beq .turn
        cmp #84
        bne .step
.turn   lda #0
        sec
        sbc guardClimb
        sta guardClimb
.step   ldx #GUARDS-1
.art    lda frame
        and #8
        beq .a0
        lda #11
.a0     ldy guardDir,x
        beq .a1
        clc
        adc #22
.a1     sta guardArt,x
        dex
        bpl .art
        rts

        subroutine
Walk    lda frame
        lsr
        bcs .done
        lda guardDir,x
        bne .left
        inc guardX,x
        lda guardX,x
        cmp EndX,x
        bne .done
        inc guardDir,x
        rts
.left   dec guardX,x
        lda guardX,x
        cmp StartX,x
        bne .done
        dec guardDir,x
.done   rts
EndX    .byte 48,0,88
RunArt  .byte 0,11,22,11
