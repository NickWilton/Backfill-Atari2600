; From one place to the other. When Jack climbs out of the last level of a place, the place goes dark first (JackOut in
; backfill.asm starts that), a few words say where he is going while the other tune begins (text.asm), and the new place lights up
; from the bottom. Only then can the level start. LIGHT counts the frames of all that down; otherwise it is 0.
; A new game begins with the words (NewGame in front.asm): there is nothing to go dark then.
LIGHTUP    = 48                 ; two frames for each floor, then the last 20 for ladders, embers and brick
LIGHTREST  = 20
FADE       = 32

; One frame of either kind, from Tick, while hold has LIGHTS set
        subroutine
Lights  jsr Here
        stx tmp
        sta tmp+1
        ldx LIGHT
        dex
        stx LIGHT-WP
        ldy PAGE+0
        txa
        cpx #LIGHTUP
        beq .gone
        bcs .fade
        tay
        bne .more
        lda #WAITMOVE           ; everything is lit: now he can start
        sta hold
.more   lsr
        bcc .done               ; every other frame
        sbc #LIGHTREST/2
        bcc .rest
        sta tmp+2
        lda #ROWS-1
        sbc tmp+2
        tax
        lda #$0E                ; the next floor up catches light,
        sta CAPS-WP,x
        lda tmp+1
        sta CAPS+ROWS-WP,x
        dex
        bmi .done
.settle txa                     ; and the one below it takes its own colours
        clc
        adc tmp
        tay
        lda Looks+5,y
        sta CAPS-WP,x
        lda Looks+5+ROWS,y
        sta CAPS+ROWS-WP,x
.done   lda PAGE+3
        rts
.rest   txa                     ; the colours that every floor shares come up together, 8 steps of brightness below at first
        lsr
        and #$0E
        sta tmp+2
        ldy tmp
        ldx #0
.line   lda Looks,y
        and #$0E
        cmp tmp+2
        lda #0
        bcc .dark
        lda Looks,y
        sbc tmp+2
.dark   sta LOOK-WP,x
        iny
        inx
        cpx #5
        bne .line
        ldx #ROWS-1
        bne .settle
.gone   lda #FINISHED           ; dark: on to the next level
        sta jackDead
        bne .done
.fade   and #3                  ; the floors in one frame, everything else two frames later
        ldx #2*ROWS-1
        cmp #3
        beq .dim
        ldx #LOOK-CAPS+4
        cmp #1
        bne .done
.dim    lda CAPS,x
        and #$0E
        beq .black
        lda CAPS,x
        sec
        sbc #2
.black  sta CAPS-WP,x
        dex
        bmi .done
        cpx #LOOK-CAPS-1
        bne .dim
        beq .done

; Copies the sprite shapes into cartridge RAM, once at power-on
        subroutine
PowerOn lda #0
        tax
.chip   sta $00,x               ; the video chip
        inx
        cpx #$2D
        bne .chip
        ldx #varsEnd-$80
.vars   sta $80-1,x
        dex
        bne .vars
        lda #2
        sta VBLANK
        lda #1
        sta CTRLPF              ; mirrored background
        sta TIM64T
        lda PAGE+3
        ldx #ARTSIZE-1
.shape  lda ArtRom,x
        sta JackArt-WP,x
        dex
        cpx #$FF
        bne .shape
        ldx #FRONTSIZE-1
        lda #0
        sta LIGHT-WP            ; (which asks for the credits)
.front  sta OLDLOOK-WP,x
        dex
        bpl .front
        lda #STEPFRAMES         ; the theme starts with the credits
        sta TEMPO-WP
        lda #$80                ; if Fire is down: that is no reason to start a game
        sta fireOld
        ifconst FIRSTLEVEL      ; make play LEVEL=6
        lda #FIRSTLEVEL-1
        sta START-WP
        endif
        ifconst ENDING          ; make play ENDING=1: as if the last level had just been finished
        lda #LEVELS-1
        sta LEVEL-WP
        sta START-WP            ; (which keeps it from being the best score)
        lda #FINISHED
        sta jackDead
        endif
        ldx #11
.text   lda FirstText,x
        sta TEXT-WP,x
        dex
        bpl .text
        jmp ClearPage
